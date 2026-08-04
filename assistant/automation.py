from __future__ import annotations

import os
import subprocess
import webbrowser
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import quote_plus

# Optional runtime dependencies (import lazily to avoid import-time failures)
pyautogui = None
pyperclip = None


@dataclass(frozen=True)
class AppTarget:
    name: str
    command: list[str] | str


class Automation:
    def __init__(self) -> None:
        self.apps: dict[str, AppTarget] = {
            "chrome": AppTarget("Chrome", "chrome"),
            "google chrome": AppTarget("Chrome", "chrome"),
            "edge": AppTarget("Microsoft Edge", "msedge"),
            "vscode": AppTarget("VS Code", "code"),
            "vs code": AppTarget("VS Code", "code"),
            "visual studio code": AppTarget("VS Code", "code"),
            "notepad": AppTarget("Notepad", "notepad"),
            "calculator": AppTarget("Calculator", "calc"),
            "task manager": AppTarget("Task Manager", "taskmgr"),
            "spotify": AppTarget("Spotify", "spotify"),
            "whatsapp": AppTarget("WhatsApp", "whatsapp"),
            "file explorer": AppTarget("File Explorer", "explorer"),
            "explorer": AppTarget("File Explorer", "explorer"),
        }
        self.platforms: dict[str, str] = {
            "amazon": "https://www.amazon.com/s?k={query}",
            "chatgpt": "https://chatgpt.com",
            "facebook": "https://www.facebook.com/search/top/?q={query}",
            "gmail": "https://mail.google.com",
            "github": "https://github.com/search?q={query}",
            "google": "https://www.google.com/search?q={query}",
            "instagram": "https://www.instagram.com/explore/search/keyword/?q={query}",
            "linkedin": "https://www.linkedin.com/search/results/all/?keywords={query}",
            "pinterest": "https://www.pinterest.com/search/pins/?q={query}",
            "reddit": "https://www.reddit.com/search/?q={query}",
            "snapchat": "https://www.snapchat.com/search/{query}",
            "stackoverflow": "https://stackoverflow.com/search?q={query}",
            "stack overflow": "https://stackoverflow.com/search?q={query}",
            "tiktok": "https://www.tiktok.com/search?q={query}",
            "tik tok": "https://www.tiktok.com/search?q={query}",
            "twitter": "https://twitter.com/search?q={query}",
            "wikipedia": "https://en.wikipedia.org/w/index.php?search={query}",
            "x": "https://twitter.com/search?q={query}",
            "youtube": "https://www.youtube.com/results?search_query={query}",
        }
        self.platform_homepages: dict[str, str] = {
            "amazon": "amazon.com",
            "chatgpt": "chatgpt.com",
            "facebook": "facebook.com",
            "gmail": "mail.google.com",
            "github": "github.com",
            "google": "google.com",
            "instagram": "instagram.com",
            "linkedin": "linkedin.com",
            "pinterest": "pinterest.com",
            "reddit": "reddit.com",
            "snapchat": "snapchat.com",
            "stackoverflow": "stackoverflow.com",
            "stack overflow": "stackoverflow.com",
            "tiktok": "tiktok.com",
            "tik tok": "tiktok.com",
            "twitter": "twitter.com",
            "wikipedia": "wikipedia.org",
            "x": "x.com",
            "youtube": "youtube.com",
        }

    def open_app(self, app_name: str) -> str:
        key = app_name.lower().strip()
        target = self.apps.get(key)
        if not target:
            return f"I do not know how to open {app_name} yet."
        try:
            subprocess.Popen(target.command if isinstance(target.command, list) else [target.command])
            return f"Opening {target.name}."
        except FileNotFoundError:
            os.startfile(f"shell:AppsFolder\\{target.name}")
            return f"Trying to open {target.name}."
        except Exception as exc:
            return f"I could not open {target.name}: {exc}"

    def open_website(self, url: str) -> str:
        if not url.startswith(("http://", "https://")):
            url = f"https://{url}"
        webbrowser.open(url)
        return f"Opening {url}."

    def open_platform(self, platform: str) -> str:
        key = platform.lower().strip()
        homepage = self.platform_homepages.get(key)
        if homepage:
            return self.open_website(homepage)
        return self.open_website(f"{key}.com")

    def platform_search(self, platform: str, query: str) -> str:
        key = platform.lower().strip()
        query = query.strip()
        encoded_query = quote_plus(query)
        template = self.platforms.get(key)
        if template:
            webbrowser.open(template.format(query=encoded_query))
            return f"Searching {platform.title()} for {query}."

        webbrowser.open(f"https://www.google.com/search?q={quote_plus(query + ' site:' + key + '.com')}")
        return f"I do not have a direct {platform.title()} search URL yet, so I searched Google for it."

    def google_search(self, query: str) -> str:
        webbrowser.open(f"https://www.google.com/search?q={quote_plus(query)}")
        return f"Searching Google for {query}."

    def youtube_search(self, query: str) -> str:
        return self.platform_search("youtube", query)

    def play_youtube(self, query: str) -> str:
        return self.platform_search("youtube", query)

    def open_gmail(self) -> str:
        webbrowser.open("https://mail.google.com")
        return "Opening Gmail."

    def open_chatgpt(self, query: str | None = None) -> str:
        webbrowser.open("https://chatgpt.com")
        if query:
            try:
                global pyperclip
                if pyperclip is None:
                    import pyperclip as _pyperclip

                    pyperclip = _pyperclip
                pyperclip.copy(query)
            except Exception:
                return "Opening ChatGPT. (Could not copy prompt to clipboard; pyperclip not available.)"
            return "Opening ChatGPT. I copied your prompt to the clipboard."
        return "Opening ChatGPT."

    def create_folder(self, folder_name: str, base: Path | None = None) -> str:
        base = base or Path.home() / "Desktop"
        path = base / folder_name.strip()
        path.mkdir(parents=True, exist_ok=True)
        return f"Folder created at {path}."

    def setup_coding_workspace(self) -> str:
        responses = [
            self.open_app("vs code"),
            self.open_app("chrome"),
            self.open_app("spotify"),
        ]
        return " ".join(responses)

    def type_clipboard(self, text: str) -> str:
        try:
            global pyperclip, pyautogui
            if pyperclip is None:
                import pyperclip as _pyperclip

                pyperclip = _pyperclip
            if pyautogui is None:
                import pyautogui as _pyautogui

                pyautogui = _pyautogui
        except Exception:
            return "Cannot type clipboard: required packages (pyperclip/pyautogui) are not available."

        pyperclip.copy(text)
        pyautogui.hotkey("ctrl", "v")
        return "Typed the clipboard text."
