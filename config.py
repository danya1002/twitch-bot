import os
import json
from dotenv import load_dotenv

load_dotenv()

TWITCH_CLIENT_ID = os.getenv("TWITCH_CLIENT_ID", "your_twitch_client_id")
TWITCH_CLIENT_SECRET = os.getenv("TWITCH_CLIENT_SECRET", "your_twitch_client_secret")
TWITCH_ACCESS_TOKEN = os.getenv("TWITCH_ACCESS_TOKEN", "your_twitch_access_token")
TWITCH_BOT_NICK = os.getenv("TWITCH_BOT_NICK", "your_bot_name")
TWITCH_CHANNEL = os.getenv("TWITCH_CHANNEL", "your_channel_name")

YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "your_youtube_api_key")
YOUTUBE_CHANNEL_ID = os.getenv("YOUTUBE_CHANNEL_ID", "your_youtube_channel_id")
YOUTUBE_VIDEO_ID = os.getenv("YOUTUBE_VIDEO_ID", "")

def validate_config():
    errors = []
    if TWITCH_CLIENT_ID == "your_twitch_client_id":
        errors.append("TWITCH_CLIENT_ID not configured")
    if TWITCH_CLIENT_SECRET == "your_twitch_client_secret":
        errors.append("TWITCH_CLIENT_SECRET not configured")
    if TWITCH_ACCESS_TOKEN == "your_twitch_access_token":
        errors.append("TWITCH_ACCESS_TOKEN not configured")
    if TWITCH_BOT_NICK == "your_bot_name":
        errors.append("TWITCH_BOT_NICK not configured")
    if TWITCH_CHANNEL == "your_channel_name":
        errors.append("TWITCH_CHANNEL not configured")
    if YOUTUBE_API_KEY == "your_youtube_api_key":
        errors.append("YOUTUBE_API_KEY not configured")
    if YOUTUBE_CHANNEL_ID == "your_youtube_channel_id":
        errors.append("YOUTUBE_CHANNEL_ID not configured")
    return errors

def save_env_file(updates):
    env_path = ".env"
    lines = []
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    for key, value in updates.items():
        found = False
        for i, line in enumerate(lines):
            if line.strip().startswith(f"{key}="):
                lines[i] = f"{key}={value}\n"
                found = True
                break
        if not found:
            lines.append(f"{key}={value}\n")
    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(lines)
