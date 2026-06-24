import os
import sys
import subprocess

def build():
    print("=" * 60)
    print("  СБОРКА EXE ФАЙЛА ДЛЯ СТРИМ-БОТА")
    print("=" * 60)

    print("\n[1/3] Проверка зависимостей...")
    try:
        import PyInstaller
        print("  PyInstaller найден")
    except ImportError:
        print("  Установка PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    print("\n[2/3] Установка зависимостей проекта...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])

    print("\n[3/3] Сборка EXE...")
    pyinstaller_cmd = [
        "pyinstaller",
        "--onefile",
        "--console",
        "--name", "StreamBot",
        "--add-data", ".env;.",
        "--add-data", "config.py;.",
        "--add-data", "twitch_bot.py;.",
        "--add-data", "youtube_bot.py;.",
        "--hidden-import", "colorama",
        "--hidden-import", "dotenv",
        "--hidden-import", "requests",
        "main.py"
    ]

    if os.name == "nt":
        pyinstaller_cmd.insert(0, sys.executable)
        pyinstaller_cmd.insert(1, "-m")
        pyinstaller_cmd.insert(2, "PyInstaller")
        result = subprocess.run(pyinstaller_cmd[3:], capture_output=True, text=True)
    else:
        result = subprocess.run(pyinstaller_cmd, capture_output=True, text=True)

    if result.returncode == 0:
        print(f"\n{'=' * 60}")
        print(f"  {Fore.GREEN}ГОТОВО!{Style.RESET_ALL}")
        print(f"  EXE файл: dist/StreamBot.exe")
        print(f"{'=' * 60}")
    else:
        print(f"\n{Fore.RED}Ошибка сборки:{Style.RESET_ALL}")
        print(result.stderr)

if __name__ == "__main__":
    try:
        from colorama import Fore, Style, init
        init()
    except ImportError:
        class Fore: RED=GREEN=YELLOW=CYAN=""; RESET=""
        class Style: BRIGHT=""; RESET_ALL=""
    build()
