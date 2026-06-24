import asyncio
import sys
import os
import threading
from datetime import datetime

os.environ["PYTHONIOENCODING"] = "utf-8"

try:
    import colorama
    colorama.init()
    from colorama import Fore, Style
except ImportError:
    class Fore:
        RED = GREEN = YELLOW = CYAN = MAGENTA = WHITE = BLUE = ""
        LIGHTRED_EX = LIGHTGREEN_EX = LIGHTYELLOW_EX = LIGHTCYAN_EX = ""
    class Style:
        BRIGHT = ""
        RESET_ALL = ""

try:
    from config import (
        TWITCH_CLIENT_ID, TWITCH_CLIENT_SECRET, TWITCH_ACCESS_TOKEN,
        TWITCH_BOT_NICK, TWITCH_CHANNEL,
        YOUTUBE_API_KEY, YOUTUBE_CHANNEL_ID, YOUTUBE_VIDEO_ID,
        validate_config, save_env_file
    )
except ImportError:
    print(f"{Fore.RED}[ERROR] config.py not found or invalid!{Style.RESET_ALL}")
    sys.exit(1)

from twitch_bot import TwitchBot
from youtube_bot import YouTubeBot

console_lock = threading.Lock()
last_twitch_data = {}
last_youtube_data = {}

def clear_screen():
    os.system("cls" if os.name == "nt" else "clear")

def print_header(title):
    print(f"\n{Fore.CYAN}{'='*60}")
    print(f"  {title}")
    print(f"{'='*60}{Style.RESET_ALL}")

def print_status(platform, data):
    with console_lock:
        if platform == "twitch":
            print(f"\n{Fore.MAGENTA}[TWITCH] {datetime.now().strftime('%H:%M:%S')}{Style.RESET_ALL}")
            stream = data.get("stream")
            chatters = data.get("chatters", {})
            followers = data.get("followers", [])
            error = data.get("error")

            if error:
                print(f"{Fore.RED}  Error: {error}{Style.RESET_ALL}")
                return

            if stream:
                print(f"{Fore.GREEN}  Stream: LIVE{Style.RESET_ALL}")
                print(f"  Title: {stream.get('title', 'N/A')}")
                print(f"  Game: {stream.get('game_name', 'N/A')}")
                print(f"  Viewers: {stream.get('viewer_count', 0)}")
            else:
                print(f"{Fore.YELLOW}  Stream: OFFLINE{Style.RESET_ALL}")

            print(f"  Chat Users: {chatters.get('total', 0)}")
            print(f"  Followers: {len(followers) if isinstance(followers, list) else followers}")
            global last_twitch_data
            last_twitch_data = data

        elif platform == "youtube":
            print(f"\n{Fore.RED}[YOUTUBE] {datetime.now().strftime('%H:%M:%S')}{Style.RESET_ALL}")
            stats = data.get("stats")
            live = data.get("live")
            messages = data.get("messages", [])
            error = data.get("error")

            if error:
                print(f"{Fore.RED}  Error: {error}{Style.RESET_ALL}")
                return

            if stats:
                print(f"  Subscribers: {stats.get('subscriberCount', 'N/A')}")
                print(f"  Total Views: {stats.get('viewCount', 'N/A')}")
                print(f"  Total Videos: {stats.get('videoCount', 'N/A')}")

            if live:
                print(f"{Fore.GREEN}  Live: ACTIVE{Style.RESET_ALL}")
                print(f"  Concurrent Viewers: {live.get('concurrentViewers', 0)}")
                if messages:
                    print(f"\n  {Fore.YELLOW}Recent Chat Messages:{Style.RESET_ALL}")
                    for msg in messages[-5:]:
                        print(f"    [{msg['author']}]: {msg['message'][:60]}")
            else:
                print(f"{Fore.YELLOW}  Live: OFFLINE{Style.RESET_ALL}")
            global last_youtube_data
            last_youtube_data = data

async def run_twitch_bot():
    bot = TwitchBot(
        TWITCH_CLIENT_ID, TWITCH_CLIENT_SECRET,
        TWITCH_ACCESS_TOKEN, TWITCH_BOT_NICK, TWITCH_CHANNEL
    )
    await bot.monitor_stream(callback=print_status)

async def run_youtube_bot():
    bot = YouTubeBot(YOUTUBE_API_KEY, YOUTUBE_CHANNEL_ID, YOUTUBE_VIDEO_ID)
    await bot.monitor_channel(callback=print_status)

def setup_wizard():
    clear_screen()
    print_header("НАСТРОЙКА БОТА")
    print("Введи свои данные (оставь пустым чтобы пропустить):\n")

    updates = {}
    twitch_id = input(f"{Fore.CYAN}Twitch Client ID: {Style.RESET_ALL}").strip()
    if twitch_id: updates["TWITCH_CLIENT_ID"] = twitch_id
    twitch_secret = input(f"{Fore.CYAN}Twitch Client Secret: {Style.RESET_ALL}").strip()
    if twitch_secret: updates["TWITCH_CLIENT_SECRET"] = twitch_secret
    twitch_token = input(f"{Fore.CYAN}Twitch OAuth Token: {Style.RESET_ALL}").strip()
    if twitch_token: updates["TWITCH_ACCESS_TOKEN"] = twitch_token
    twitch_nick = input(f"{Fore.CYAN}Twitch Bot Nickname: {Style.RESET_ALL}").strip()
    if twitch_nick: updates["TWITCH_BOT_NICK"] = twitch_nick
    twitch_channel = input(f"{Fore.CYAN}Twitch Channel: {Style.RESET_ALL}").strip()
    if twitch_channel: updates["TWITCH_CHANNEL"] = twitch_channel

    yt_key = input(f"{Fore.RED}YouTube API Key: {Style.RESET_ALL}").strip()
    if yt_key: updates["YOUTUBE_API_KEY"] = yt_key
    yt_channel = input(f"{Fore.RED}YouTube Channel ID: {Style.RESET_ALL}").strip()
    if yt_channel: updates["YOUTUBE_CHANNEL_ID"] = yt_channel

    if updates:
        save_env_file(updates)
        print(f"\n{Fore.GREEN}[OK] Настройки сохранены в .env{Style.RESET_ALL}")

    input(f"\n{Fore.YELLOW}Нажми Enter чтобы продолжить...{Style.RESET_ALL}")

async def main():
    clear_screen()
    print_header("СТРИМ-БОТ ДЛЯ TWITCH & YOUTUBE v2.0")
    print(f"{Fore.GREEN}  Контроль зрителей, чата и статистики{Style.RESET_ALL}\n")

    while True:
        errors = validate_config()
        status_color = Fore.GREEN if not errors else Fore.YELLOW

        print(f"\n{Fore.CYAN}ГЛАВНОЕ МЕНЮ:{Style.RESET_ALL}")
        print(f"  {status_color}[1]{Style.RESET_ALL} Запустить Twitch бота")
        print(f"  {status_color}[2]{Style.RESET_ALL} Запустить YouTube бота")
        print(f"  {status_color}[3]{Style.RESET_ALL} Запустить всё вместе")
        print(f"  {status_color}[4]{Style.RESET_ALL} Настройки")
        print(f"  {status_color}[5]{Style.RESET_ALL} Помощь / Как получить API ключи")
        print(f"  {status_color}[0]{Style.RESET_ALL} Выход\n")

        if errors:
            print(f"{Fore.YELLOW}[!] Найдены не настроенные параметры:{Style.RESET_ALL}")
            for e in errors:
                print(f"     {Fore.RED}* {e}{Style.RESET_ALL}")
            print()

        choice = input(f"{Fore.CYAN}Твой выбор: {Style.RESET_ALL}").strip()

        if choice == "1":
            errors = validate_config()
            twitch_errors = [e for e in errors if "TWITCH" in e]
            if twitch_errors:
                print(f"{Fore.RED}[!] Сначала настрой Twitch в меню 4{Style.RESET_ALL}")
                input("Нажми Enter...")
                continue
            clear_screen()
            print_header("TWITCH МОНИТОР")
            print(f"{Fore.YELLOW}Нажми Ctrl+C для остановки{Style.RESET_ALL}\n")
            try:
                await run_twitch_bot()
            except KeyboardInterrupt:
                pass

        elif choice == "2":
            errors = validate_config()
            yt_errors = [e for e in errors if "YOUTUBE" in e]
            if yt_errors:
                print(f"{Fore.RED}[!] Сначала настрой YouTube в меню 4{Style.RESET_ALL}")
                input("Нажми Enter...")
                continue
            clear_screen()
            print_header("YOUTUBE МОНИТОР")
            print(f"{Fore.YELLOW}Нажми Ctrl+C для остановки{Style.RESET_ALL}\n")
            try:
                await run_youtube_bot()
            except KeyboardInterrupt:
                pass

        elif choice == "3":
            errors = validate_config()
            if errors:
                print(f"{Fore.RED}[!] Сначала настрой все параметры в меню 4{Style.RESET_ALL}")
                input("Нажми Enter...")
                continue
            clear_screen()
            print_header("TWITCH + YOUTUBE МОНИТОР")
            print(f"{Fore.YELLOW}Нажми Ctrl+C для остановки{Style.RESET_ALL}\n")
            try:
                await asyncio.gather(run_twitch_bot(), run_youtube_bot())
            except KeyboardInterrupt:
                pass

        elif choice == "4":
            setup_wizard()

        elif choice == "5":
            clear_screen()
            print_header("КАК ПОЛУЧИТЬ API КЛЮЧИ")
            print(f"""
{Fore.CYAN}TWITCH:{Style.RESET_ALL}
1. Зайди на https://dev.twitch.tv/console/apps
2. Нажми "Register Your Application"
3. Скопируй Client ID и сгенерируй Client Secret
4. OAuth токен: https://twitchtokengenerator.com

{Fore.RED}YOUTUBE:{Style.RESET_ALL}
1. Зайди на https://console.cloud.google.com
2. Создай проект -> Включи YouTube Data API v3
3. Создай API ключ в разделе Credentials
4. Channel ID: в URL канала после /channel/

{Fore.YELLOW}Подробнее:{Style.RESET_ALL} открой файл README.md
            """)
            input(f"{Fore.YELLOW}Нажми Enter чтобы вернуться...{Style.RESET_ALL}")

        elif choice == "0":
            print(f"\n{Fore.GREEN}До свидания!{Style.RESET_ALL}")
            break

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}Программа остановлена{Style.RESET_ALL}")
    except Exception as e:
        print(f"\n{Fore.RED}Критическая ошибка: {e}{Style.RESET_ALL}")
        input("Нажми Enter для выхода...")
