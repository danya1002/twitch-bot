import asyncio
import time
import requests
from datetime import datetime

class TwitchBot:
    def __init__(self, client_id, client_secret, access_token, bot_nick, channel):
        self.client_id = client_id
        self.client_secret = client_secret
        self.access_token = access_token
        self.bot_nick = bot_nick.lower()
        self.channel = channel.lower()
        self.user_id = None
        self.channel_id = None
        self.running = False
        self.viewers = set()
        self.followers_count = 0
        self.stream_uptime = "Offline"
        self.start_time = None

    def _get_headers(self):
        return {
            "Client-ID": self.client_id,
            "Authorization": f"Bearer {self.access_token}"
        }

    def get_user_id(self, username):
        url = f"https://api.twitch.tv/helix/users?login={username}"
        resp = requests.get(url, headers=self._get_headers())
        if resp.status_code == 200:
            data = resp.json()
            if data["data"]:
                return data["data"][0]["id"]
        return None

    def get_stream_info(self):
        if not self.channel_id:
            self.channel_id = self.get_user_id(self.channel)
        url = f"https://api.twitch.tv/helix/streams?user_id={self.channel_id}"
        resp = requests.get(url, headers=self._get_headers())
        if resp.status_code == 200:
            data = resp.json()
            if data["data"]:
                stream = data["data"][0]
                self.stream_uptime = stream.get("started_at", "Unknown")
                return stream
        self.stream_uptime = "Offline"
        return None

    def get_followers(self):
        if not self.channel_id:
            self.channel_id = self.get_user_id(self.channel)
        url = f"https://api.twitch.tv/helix/channels/followers?broadcaster_id={self.channel_id}"
        resp = requests.get(url, headers=self._get_headers())
        if resp.status_code == 200:
            data = resp.json()
            self.followers_count = data.get("total", 0)
            return data.get("data", [])
        return []

    def get_chatters(self):
        url = f"https://tmi.twitch.tv/group/user/{self.channel}/chatters"
        try:
            resp = requests.get(url, timeout=5)
            if resp.status_code == 200:
                data = resp.json()
                chatters = data.get("chatters", {})
                all_viewers = []
                for group in ["vips", "moderators", "staff", "admins", "global_mods", "viewers"]:
                    all_viewers.extend(chatters.get(group, []))
                self.viewers = set(all_viewers)
                return {
                    "total": data.get("chatter_count", 0),
                    "viewers": all_viewers
                }
        except:
            pass
        return {"total": 0, "viewers": []}

    def send_chat_message(self, message):
        import socket
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)
            sock.connect(("irc.chat.twitch.tv", 6667))
            sock.send(f"PASS oauth:{self.access_token}\n".encode())
            sock.send(f"NICK {self.bot_nick}\n".encode())
            sock.send(f"JOIN #{self.channel}\n".encode())
            time.sleep(1)
            sock.send(f"PRIVMSG #{self.channel} :{message}\n".encode())
            sock.close()
            return True
        except Exception as e:
            return False

    async def monitor_stream(self, callback=None):
        self.running = True
        self.channel_id = self.get_user_id(self.channel) if not self.channel_id else self.channel_id
        while self.running:
            try:
                stream = self.get_stream_info()
                chatters = self.get_chatters()
                followers = self.get_followers()
                if callback:
                    callback({
                        "platform": "twitch",
                        "stream": stream,
                        "chatters": chatters,
                        "followers": followers
                    })
            except Exception as e:
                if callback:
                    callback({"platform": "twitch", "error": str(e)})
            await asyncio.sleep(15)

    def stop(self):
        self.running = False
