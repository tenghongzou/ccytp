# CCYTP Channel Pipeline — YouTube API CLI Client

This directory contains the verbatim Python command-line client scripts used by **CCYTP Channel Pipeline**, a personal-use automation tool built exclusively for the owner of the YouTube channel [https://www.youtube.com/@smallpoint6150](https://www.youtube.com/@smallpoint6150).

- **Website**: [https://tenghongzou.github.io/ccytp/](https://tenghongzou.github.io/ccytp/)
- **Privacy Policy**: [https://tenghongzou.github.io/ccytp/privacy.html](https://tenghongzou.github.io/ccytp/privacy.html)
- **Terms of Service**: [https://tenghongzou.github.io/ccytp/terms.html](https://tenghongzou.github.io/ccytp/terms.html)

Powered by [YouTube API Services](https://developers.google.com/youtube).

---

## Files

| File | Description |
| --- | --- |
| `yt.py` | Handles local OAuth 2.0 Installed App authorization (`InstalledAppFlow`), refreshes/stores OAuth tokens locally, initializes the `youtube` v3 and `youtubeAnalytics` v2 API clients, and prints a basic channel report (`channels.list`, `playlistItems.list`). |
| `upload.py` | Uploads a locally produced MP4 video to the authorized channel via `videos.insert` (resumable upload with exponential backoff for 5xx errors) and optionally applies a custom thumbnail via `thumbnails.set`. |

> **Security notice**: No API keys, OAuth client secrets, or tokens are included in this repository.

---

## Prerequisites

1. **Python 3.10+**
2. Install required Google API Python libraries:
   ```bash
   pip install google-api-python-client google-auth-oauthlib google-auth-httplib2
   ```
3. **Your own Google Cloud OAuth 2.0 Desktop credentials (`client_secret.json`)**:
   - Create a Desktop App OAuth 2.0 Client ID in your own Google Cloud project with YouTube Data API v3 and YouTube Analytics API enabled.
   - Download the JSON file and save it locally as `secrets/client_secret.json` in the parent directory of this `client/` folder:
     ```text
     <project-root>/
     ├── client/
     │   ├── yt.py
     │   └── upload.py
     └── secrets/
         ├── client_secret.json   # Your own OAuth client secret (local only, never committed)
         └── token.json           # Generated automatically after OAuth consent (local only)
     ```

---

## Usage

### 1. First-Time OAuth 2.0 Authorization (Local Only)

Run the following command from `<project-root>`:

```bash
python client/yt.py auth
```

- Starts a local loopback OAuth 2.0 Installed App flow (`prompt="consent"`, `access_type="offline"`).
- Prints an authorization URL for the channel owner to sign in with their own Google account and approve access.
- Saves the resulting OAuth credentials locally to `secrets/token.json`. Tokens are **never** sent to any external server and are refreshed locally when expired.

### 2. Fetch Channel & Uploads Report

```bash
python client/yt.py report
```

Calls `channels.list` (`mine=True`) and `playlistItems.list` to output JSON status for the owner's channel.

### 3. Upload a Video & Custom Thumbnail

Prepare a local `meta.json` file:

```json
{
  "title": "Example Video Title",
  "description": "Video description citing Taiwan Government Open Data sources.",
  "tags": ["open data", "data explainer"],
  "categoryId": 27,
  "defaultLanguage": "zh-TW",
  "thumbnail": "path/to/thumbnail.png",
  "containsSyntheticMedia": true
}
```

Then run:

```bash
python client/upload.py path/to/video.mp4 --meta path/to/meta.json --privacy private
```

Optional flags:
- `--privacy private|unlisted|public` (defaults to `private`)
- `--publish-at 2026-12-10T12:00:00Z` (schedules publication in ISO 8601 format; sets initial status to `private`)

---

## OAuth Scopes Used

- `https://www.googleapis.com/auth/youtube.upload` — Upload videos to the owner's own channel.
- `https://www.googleapis.com/auth/youtube.force-ssl` — Manage videos/metadata/thumbnails and read channel/video information for the owner's own channel.
- `https://www.googleapis.com/auth/yt-analytics.readonly` — Read YouTube Analytics reports for the owner's own channel.

---

## Data Storage & Revoking Access

- **Local-only storage**: Both `secrets/client_secret.json` and `secrets/token.json` stay strictly on the user's local computer. There is no backend server, remote database, or third-party data sharing.
- **Revoke access at any time**: Visit [https://myaccount.google.com/permissions](https://myaccount.google.com/permissions) to revoke access for **CCYTP Channel Pipeline**, and delete `secrets/token.json` locally.

---

## 繁體中文簡要說明

本目錄收錄個人自用命令列工具 **CCYTP Channel Pipeline** 的 YouTube API 用戶端腳本（`yt.py`、`upload.py`），僅供頻道擁有者操作單一頻道 [@smallpoint6150](https://www.youtube.com/@smallpoint6150)。

1. 本儲存庫**不含任何金鑰或權杖**。執行前需自行準備 Google Cloud OAuth 2.0 桌面應用程式憑證並放於上層目錄 `secrets/client_secret.json`。
2. 首次執行 `python client/yt.py auth` 進行本機 OAuth 授權，權杖僅儲存在本機 `secrets/token.json`，不會傳送至任何遠端伺服器。
3. 使用 `python client/upload.py <video.mp4> --meta <meta.json>` 上傳影片與縮圖。
4. 可隨時前往 [https://myaccount.google.com/permissions](https://myaccount.google.com/permissions) 撤銷授權並刪除本機 `secrets/token.json`。
