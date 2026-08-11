import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build

VIDEO_ID = "PTcwIjVIy8MDr5oB"

SCOPES = ["https://www.googleapis.com/auth/youtube.force-ssl"]


def get_credentials():
    creds = None

    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file(
            "token.json",
            SCOPES
        )

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())

            # Refreshed token is saved for this workflow run.
            with open("token.json", "w") as token:
                token.write(creds.to_json())
        else:
            raise Exception(
                "OAuth token invalid or expired. "
                "A new authorization is required."
            )

    return creds


def update_title(youtube):
    response = youtube.videos().list(
        part="snippet,statistics",
        id=VIDEO_ID
    ).execute()

    if not response.get("items"):
        raise Exception("Video not found.")

    video = response["items"][0]
    snippet = video["snippet"]
    statistics = video["statistics"]

    views = int(statistics.get("viewCount", 0))

    if views == 1:
        view_word = "view"
    else:
        view_word = "views"

    new_title = f"This video has {views:,} {view_word}"
    old_title = snippet["title"]

    print(f"Current views: {views:,}")
    print(f"Current title: {old_title}")
    print(f"New title: {new_title}")

    if old_title == new_title:
        print("Title already up to date.")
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

    print("Title successfully updated!")


def main():
    print("YouTube View Counter started...")

    creds = get_credentials()

    youtube = build(
        "youtube",
        "v3",
        credentials=creds
    )

    update_title(youtube)


if __name__ == "__main__":
    main()
