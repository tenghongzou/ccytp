"""上傳影片到授權頻道（YouTube Data API v3 videos.insert，可續傳上傳）。

用法：
  uv run python pipeline/upload.py <video.mp4> --meta <meta.json> [--privacy private|unlisted|public] [--publish-at ISO8601]

meta.json 欄位：title, description, tags(list), categoryId(預設 27 教育), defaultLanguage(預設 zh-TW),
                thumbnail(選填，圖檔路徑), containsSyntheticMedia(預設 true)
"""
import argparse
import json
import sys
import time
from pathlib import Path

from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

sys.path.insert(0, str(Path(__file__).parent))
from yt import youtube  # noqa: E402

RETRY_STATUS = {500, 502, 503, 504}


def upload(video: Path, meta: dict, privacy: str, publish_at: str | None) -> str:
    yt = youtube()
    status = {
        "privacyStatus": "private" if publish_at else privacy,
        "selfDeclaredMadeForKids": False,
        "containsSyntheticMedia": meta.get("containsSyntheticMedia", True),
    }
    if publish_at:
        status["publishAt"] = publish_at
    body = {
        "snippet": {
            "title": meta["title"][:100],
            "description": meta.get("description", "")[:5000],
            "tags": meta.get("tags", []),
            "categoryId": str(meta.get("categoryId", 27)),
            "defaultLanguage": meta.get("defaultLanguage", "zh-TW"),
            "defaultAudioLanguage": meta.get("defaultLanguage", "zh-TW"),
        },
        "status": status,
    }
    media = MediaFileUpload(str(video), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True)
    req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
    resp, retries = None, 0
    while resp is None:
        try:
            st, resp = req.next_chunk()
            if st:
                print(f"上傳中 {st.progress() * 100:.0f}%")
        except HttpError as e:
            if e.resp.status in RETRY_STATUS and retries < 5:
                retries += 1
                time.sleep(2**retries)
                continue
            raise
    vid = resp["id"]
    print(f"上傳完成 video_id={vid} 狀態={resp['status']['privacyStatus']}")
    thumb = meta.get("thumbnail")
    if thumb:
        yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumb)).execute()
        print("縮圖已設定")
    return vid


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("video", type=Path)
    ap.add_argument("--meta", type=Path, required=True)
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    ap.add_argument("--publish-at", default=None)
    a = ap.parse_args()
    meta = json.loads(a.meta.read_text(encoding="utf-8"))
    upload(a.video, meta, a.privacy, a.publish_at)


if __name__ == "__main__":
    main()
