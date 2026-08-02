import sys
from googleapiclient.discovery import build
from config import API_KEY


def youtubeClient():
    """
    Setup YouTube Data API v3 authentication.
    API key is loaded from config.py (kept out of version control).
    """
    try:
        youtube = build('youtube', 'v3', developerKey=API_KEY)
    except Exception as e:
        sys.stderr.write("Failed to create YouTube client: {}\n".format(str(e)))
        sys.exit(1)

    return youtube