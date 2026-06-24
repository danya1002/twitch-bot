import asyncio
import time
import requests
from datetime import datetime

class YouTubeBot:
    def __init__(self, api_key, channel_id, video_id=""):
        self.api_key = api_key
        self.channel_id = channel_id
        self.video_id = video_id
        self.running = False
        self.viewers_count = 0
        self.subscribers_count = 0
        self.live_chat_messages = []
        self.live_details = {}

    def _get_channel_stats(self):
        url = "https://www.googleapis.com/youtube/v3/channels"
        params = {
            "part": "statistics",
            "id": self.channel_id,
            "key": self.api_key
        }
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("items"):
                    stats = data["items"][0]["statistics"]
                    self.subscribers_count = int(stats.get("subscriberCount", 0))
                    return stats
        except:
            pass
        return None

    def _get_live_video_id(self):
        url = "https://www.googleapis.com/youtube/v3/search"
        params = {
            "part": "id",
            "channelId": self.channel_id,
            "eventType": "live",
            "type": "video",
            "key": self.api_key
        }
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("items"):
                    self.video_id = data["items"][0]["id"]["videoId"]
                    return self.video_id
        except:
            pass
        return None

    def _get_live_stream_details(self):
        if not self.video_id:
            self._get_live_video_id()
        if not self.video_id:
            return None
        url = "https://www.googleapis.com/youtube/v3/videos"
        params = {
            "part": "liveStreamingDetails",
            "id": self.video_id,
            "key": self.api_key
        }
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("items"):
                    details = data["items"][0]["liveStreamingDetails"]
                    self.live_details = details
                    self.viewers_count = int(details.get("concurrentViewers", 0))
                    return details
        except:
            pass
        return None

    def _get_live_chat_messages(self):
        if not self.live_details.get("activeLiveChatId"):
            return []
        chat_id = self.live_details["activeLiveChatId"]
        url = "https://www.googleapis.com/youtube/v3/liveChat/messages"
        params = {
            "liveChatId": chat_id,
            "part": "snippet,authorDetails",
            "key": self.api_key,
            "maxResults": 50
        }
        try:
            resp = requests.get(url, params=params, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                messages = []
                for item in data.get("items", []):
                    messages.append({
                        "author": item["authorDetails"]["displayName"],
                        "message": item["snippet"]["displayMessage"],
                        "time": item["snippet"]["publishedAt"]
                    })
                self.live_chat_messages = messages[-20:]
                return messages
        except:
            pass
        return []

    async def monitor_channel(self, callback=None):
        self.running = True
        while self.running:
            try:
                stats = self._get_channel_stats()
                live = self._get_live_stream_details()
                messages = self._get_live_chat_messages() if self.video_id else []
                if callback:
                    callback({
                        "platform": "youtube",
                        "stats": stats,
                        "live": live,
                        "messages": messages
                    })
            except Exception as e:
                if callback:
                    callback({"platform": "youtube", "error": str(e)})
            await asyncio.sleep(20)

    def stop(self):
        self.running = False
