"""YouTube API 共用：OAuth 授權與 service 物件。

第一次執行 `uv run python pipeline/yt.py auth` 會開瀏覽器請頻道擁有者授權；
之後權杖存在 secrets/token.json 並自動更新。
"""
import json
import sys
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

ROOT = Path(__file__).resolve().parent.parent
SECRETS = ROOT / "secrets"
CLIENT = SECRETS / "client_secret.json"
TOKEN = SECRETS / "token.json"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.force-ssl",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def credentials(interactive: bool = False) -> Credentials:
    creds = Credentials.from_authorized_user_file(str(TOKEN), SCOPES) if TOKEN.exists() else None
    if creds and creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
        except Exception:
            creds = None
    if not creds or not creds.valid:
        if not interactive:
            raise SystemExit("YouTube 授權失效，需要使用者重新執行：uv run python pipeline/yt.py auth")
        flow = InstalledAppFlow.from_client_secrets_file(str(CLIENT), SCOPES)
        creds = flow.run_local_server(port=0, prompt="consent", access_type="offline", open_browser=False)
    TOKEN.write_text(creds.to_json(), encoding="utf-8")
    return creds


def youtube():
    return build("youtube", "v3", credentials=credentials())


def analytics():
    return build("youtubeAnalytics", "v2", credentials=credentials())


def channel_report() -> dict:
    yt = youtube()
    ch = yt.channels().list(part="snippet,statistics,status,brandingSettings,contentDetails", mine=True).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    vids = yt.playlistItems().list(part="snippet,status", playlistId=uploads, maxResults=50).execute().get("items", [])
    return {
        "id": ch["id"],
        "title": ch["snippet"]["title"],
        "description": ch["snippet"].get("description", ""),
        "customUrl": ch["snippet"].get("customUrl"),
        "publishedAt": ch["snippet"]["publishedAt"],
        "country": ch["snippet"].get("country"),
        "statistics": ch["statistics"],
        "status": ch["status"],
        "videos": [
            {"title": v["snippet"]["title"], "publishedAt": v["snippet"]["publishedAt"], "privacy": v["status"]["privacyStatus"]}
            for v in vids
        ],
    }


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "report"
    if cmd == "auth":
        credentials(interactive=True)
        print("授權完成")
    print(json.dumps(channel_report(), ensure_ascii=False, indent=1))
