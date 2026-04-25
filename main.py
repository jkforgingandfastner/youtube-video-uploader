import os
import json
import time
import schedule
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

# 🔐 Authentication (runs once, then saves token)
def authenticate():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        flow = InstalledAppFlow.from_client_secrets_file(
            "client_secret.json", SCOPES)
        creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return build("youtube", "v3", credentials=creds)

# 📤 Upload function
def upload_video(youtube, video_path, title, description, tags):
    request = youtube.videos().insert(
        part="snippet,status",
        body={
            "snippet": {
                "title": title,
                "description": description,
                "tags": tags,
                "categoryId": "22"
            },
            "status": {
                "privacyStatus": "public"
            }
        },
        media_body=MediaFileUpload(video_path)
    )

    response = request.execute()
    print(f"✅ Uploaded: {title} | ID: {response['id']}")

# 📂 Load metadata
def load_metadata():
    with open("metadata.json", "r") as f:
        return json.load(f)["videos"]

# 🚀 Upload 5 videos
def upload_daily():
    print("🚀 Starting upload...")

    youtube = authenticate()
    videos = load_metadata()

    count = 0

    for video in videos:
        if count >= 5:
            break

        file_path = os.path.join("videos", video["filename"])

        if not os.path.exists(file_path):
            print(f"❌ File not found: {file_path}")
            continue

        try:
            upload_video(
                youtube,
                file_path,
                video["title"],
                video["description"],
                video["tags"]
            )
            count += 1
            time.sleep(10)  # avoid rate limits

        except Exception as e:
            print(f"⚠️ Error uploading {video['filename']}: {e}")

    print("🎉 Done uploading 5 videos!")

# ⏰ Scheduler
def start_scheduler():
    schedule.every().day.at("10:00").do(upload_daily)

    print("⏰ Scheduler started...")

    while True:
        schedule.run_pending()
        time.sleep(60)

# ▶️ Run
if __name__ == "__main__":
    upload_daily()