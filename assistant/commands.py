from __future__ import annotations

import re
from dataclasses import dataclass

from assistant.ai_chat import AIChat
from assistant.automation import Automation
from assistant.memory import MemoryStore
from assistant.utils import normalize_text
from assistant.windows_control import WindowsController


@dataclass(frozen=True)
class CommandResult:
    response: str
    handled: bool = True
    success: bool = True


class CommandRouter:
    def __init__(self, automation: Automation, windows: WindowsController, ai_chat: AIChat, memory: MemoryStore) -> None:
        self.automation = automation
        self.windows = windows
        self.ai_chat = ai_chat
        self.memory = memory

    def handle(self, text: str) -> CommandResult:
        result = self.handle_local(text)
        if result is not None:
            return result

        command = normalize_text(text)
        answer = self.ai_chat.reply(command)
        self.memory.log_command(command, answer, True)
        return CommandResult(answer)

    def handle_local(self, text: str) -> CommandResult | None:
        """Try to run a local command. Returns None when the text is not a local command."""
        command = normalize_text(text)
        if not command:
            return CommandResult("I did not catch that.", success=False)

        result = self._handle_local(command)
        if result.handled:
            self.memory.log_command(command, result.response, result.success)
            return result
        return None

    def _handle_local(self, command: str) -> CommandResult:
        if command in {"stop speaking", "be quiet", "silence"}:
            return CommandResult("Stopping speech.")

        platform_search_match = re.search(
            r"^(?:open\s+)?(.+?)\s+(?:and\s+)?search\s+(?:for\s+)?(.+)$",
            command,
        )
        if platform_search_match:
            platform = platform_search_match.group(1).strip()
            query = platform_search_match.group(2).strip()
            if platform in self.automation.platforms:
                return CommandResult(self.automation.platform_search(platform, query))

        search_on_platform_match = re.search(r"^search\s+(.+?)\s+(?:on|in|par|pe)\s+(.+)$", command)
        if search_on_platform_match:
            query = search_on_platform_match.group(1).strip()
            platform = search_on_platform_match.group(2).strip()
            return CommandResult(self.automation.platform_search(platform, query))

        platform_for_query_match = re.search(r"^(.+?)\s+(?:par|pe|on|in)\s+(.+?)\s+search\s+karo$", command)
        if platform_for_query_match:
            platform = platform_for_query_match.group(1).strip()
            query = platform_for_query_match.group(2).strip()
            return CommandResult(self.automation.platform_search(platform, query))

        app_match = re.search(r"^(open|launch|start)\s+(.+)$", command)
        if app_match:
            target = app_match.group(2).strip()
            website_aliases = {
                "youtube": "youtube.com",
                "google": "google.com",
                "gmail": "mail.google.com",
                "github": "github.com",
            }
            if target in website_aliases:
                return CommandResult(self.automation.open_website(website_aliases[target]))
            if target in self.automation.platform_homepages:
                return CommandResult(self.automation.open_platform(target))
            if "." in target and " " not in target:
                return CommandResult(self.automation.open_website(target))
            app_response = self.automation.open_app(target)
            if app_response.startswith("I do not know how to open"):
                return CommandResult(self.automation.open_platform(target))
            return CommandResult(app_response)

        youtube_match = re.search(r"search (.+) on youtube", command)
        if youtube_match:
            return CommandResult(self.automation.youtube_search(youtube_match.group(1)))

        play_match = re.search(r"play (.+) on youtube", command)
        if play_match:
            return CommandResult(self.automation.play_youtube(play_match.group(1)))

        if command.startswith("search "):
            query = command.removeprefix("search ").strip()
            return CommandResult(self.automation.google_search(query))

        if command == "open gmail":
            return CommandResult(self.automation.open_gmail())

        if command.startswith("search chatgpt"):
            query = command.removeprefix("search chatgpt").strip()
            return CommandResult(self.automation.open_chatgpt(query or None))

        if command in {"setup coding workspace", "start coding workspace"}:
            return CommandResult(self.automation.setup_coding_workspace())

        folder_match = re.search(r"create folder (.+)", command)
        if folder_match:
            return CommandResult(self.automation.create_folder(folder_match.group(1)))

        if "shutdown" in command:
            return CommandResult(self.windows.shutdown())
        if "restart" in command:
            return CommandResult(self.windows.restart())
        if command in {"lock pc", "lock computer", "lock windows"}:
            return CommandResult(self.windows.lock())
        if command in {"sleep pc", "sleep computer", "put pc to sleep"}:
            return CommandResult(self.windows.sleep())
        if "volume up" in command or "increase volume" in command:
            return CommandResult(self.windows.volume_up())
        if "volume down" in command or "decrease volume" in command:
            return CommandResult(self.windows.volume_down())
        if "mute" in command:
            return CommandResult(self.windows.mute())
        if "screenshot" in command:
            return CommandResult(self.windows.screenshot())
        if "empty recycle bin" in command:
            return CommandResult(self.windows.empty_recycle_bin())
        if "wifi on" in command or "turn on wifi" in command:
            return CommandResult(self.windows.wifi(True))
        if "wifi off" in command or "turn off wifi" in command:
            return CommandResult(self.windows.wifi(False))

        brightness_match = re.search(r"brightness (?:to )?(\d{1,3})", command)
        if brightness_match:
            return CommandResult(self.windows.set_brightness(int(brightness_match.group(1))))

        return CommandResult("", handled=False)
