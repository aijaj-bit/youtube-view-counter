import os
import re
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

VIDEO_ID = "zg-zA9cYgyM"

# 15 minutes = 900 seconds
CHECK_INTERVAL = 900

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]

def get_credentials():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(
                "credentials.json", SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open("token.json", "w") as token:
            token.write(creds.to_json())

    return creds


def update_title(youtube):
    response = youtube.videos().list(
        part="snippet,statistics",
        id=VIDEO_ID
    ).execute()

    if not response.get("items"):
        print("Video nahi mila.")
        return

    video = response["items"][0]
    snippet = video["snippet"]
    statistics = video["statistics"]

    views = int(statistics.get("viewCount", 0))
    old_title = snippet["title"]

    new_title = f"This video has {views:,} views"

    print(f"Current views: {views:,}")
    print(f"Current title: {old_title}")
    print(f"New title:     {new_title}")

    if old_title == new_title:
        print("Title already updated hai.")
        return

    youtube.videos().update(
        part="snippet",
        body={
            "id": VIDEO_ID,
            "snippet": {
                "title": new_title,
                "description": snippet.get("description", ""),
                "tags": snippet.get("tags", []),
                "categoryId": snippet["categoryId"],
            }
        }
    ).execute()

    print("✅ Title successfully update ho gaya!")


def main():
    print("YouTube View Counter started...")
    print("Video ID:", VIDEO_ID)

    creds = get_credentials()
    youtube = build("youtube", "v3", credentials=creds)

    while True:
        try:
            update_title(youtube)
        except Exception as e:
            print("Error:", e)

        print(f"Next check in {CHECK_INTERVAL // 60} minutes...")
        time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
