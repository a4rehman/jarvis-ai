from __future__ import annotations

import threading
from tkinter import messagebox

import customtkinter as ctk

from assistant.config import load_settings
from assistant.core import JarvisAssistant
from gui.themes import COLORS


class JarvisApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Jarvis AI Assistant")
        self.geometry("1020x700")
        self.minsize(880, 600)
        self.configure(fg_color=COLORS["bg"])

        self.assistant = JarvisAssistant(load_settings(), confirm=self.confirm_action)
        self._build_ui()
        self._poll_events()
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _build_ui(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", padx=28, pady=(24, 12))
        header.grid_columnconfigure(0, weight=1)

        brand = ctk.CTkFrame(header, fg_color="transparent")
        brand.grid(row=0, column=0, sticky="w")

        title = ctk.CTkLabel(
            brand,
            text="J A R V I S",
            font=ctk.CTkFont(size=34, weight="bold"),
            text_color=COLORS["accent"],
        )
        title.grid(row=0, column=0, sticky="w")

        subtitle = ctk.CTkLabel(
            brand,
            text="Your intelligent Windows companion",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["muted"],
        )
        subtitle.grid(row=1, column=0, sticky="w", pady=(2, 0))

        self.status_pill = ctk.CTkFrame(
            header,
            fg_color=COLORS["panel"],
            border_width=1,
            border_color=COLORS["panel_border"],
            corner_radius=18,
        )
        self.status_pill.grid(row=0, column=1, sticky="e")
        self.status_dot = ctk.CTkLabel(
            self.status_pill,
            text="●",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["muted_dim"],
        )
        self.status_dot.grid(row=0, column=0, padx=(14, 2), pady=8)
        self.status_label = ctk.CTkLabel(
            self.status_pill,
            text="Idle",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=COLORS["muted"],
        )
        self.status_label.grid(row=0, column=1, padx=(0, 16))

        body = ctk.CTkFrame(self, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew", padx=28, pady=12)
        body.grid_columnconfigure(0, weight=3)
        body.grid_columnconfigure(1, weight=1)
        body.grid_rowconfigure(0, weight=1)

        chat_panel = ctk.CTkFrame(
            body,
            fg_color=COLORS["panel"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["panel_border"],
        )
        chat_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 16))
        chat_panel.grid_rowconfigure(0, weight=1)
        chat_panel.grid_columnconfigure(0, weight=1)

        self.chat_box = ctk.CTkTextbox(
            chat_panel,
            wrap="word",
            fg_color="transparent",
            text_color=COLORS["text"],
            border_spacing=12,
            font=ctk.CTkFont(size=14),
        )
        self.chat_box.grid(row=0, column=0, sticky="nsew", padx=10, pady=12)
        self.chat_box.configure(state="disabled")

        command_row = ctk.CTkFrame(chat_panel, fg_color="transparent")
        command_row.grid(row=1, column=0, sticky="ew", padx=16, pady=(0, 16))
        command_row.grid_columnconfigure(0, weight=1)

        self.command_entry = ctk.CTkEntry(
            command_row,
            placeholder_text="Type a command or question...",
            height=44,
            fg_color=COLORS["panel_alt"],
            border_color=COLORS["panel_border"],
            corner_radius=12,
        )
        self.command_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        self.command_entry.bind("<Return>", lambda _: self.submit_text())

        send_button = ctk.CTkButton(
            command_row,
            text="Send",
            width=92,
            height=44,
            corner_radius=12,
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_glow"],
            text_color="#1a1204",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.submit_text,
        )
        send_button.grid(row=0, column=1)

        side_panel = ctk.CTkFrame(
            body,
            fg_color=COLORS["panel"],
            corner_radius=16,
            border_width=1,
            border_color=COLORS["panel_border"],
        )
        side_panel.grid(row=0, column=1, sticky="nsew")
        side_panel.grid_columnconfigure(0, weight=1)

        self.mic_button = ctk.CTkButton(
            side_panel,
            text="Hold / Tap Mic",
            height=80,
            corner_radius=16,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_glow"],
            text_color="#1a1204",
            command=self.push_to_talk,
        )
        self.mic_button.grid(row=0, column=0, sticky="ew", padx=16, pady=(18, 10))

        self.listen_switch = ctk.CTkSwitch(side_panel, text="Continuous listener", command=self.toggle_listener)
        self.listen_switch.grid(row=1, column=0, sticky="w", padx=16, pady=8)

        self.mode_switch = ctk.CTkSwitch(side_panel, text="Skip wake word", command=self.toggle_mode)
        self.mode_switch.grid(row=2, column=0, sticky="w", padx=16, pady=8)

        ctk.CTkLabel(
            side_panel,
            text="QUICK COMMANDS",
            text_color=COLORS["muted"],
            font=ctk.CTkFont(size=11, weight="bold"),
            anchor="w",
        ).grid(row=3, column=0, sticky="ew", padx=16, pady=(26, 8))

        for row, label in enumerate(
            ["Open Chrome", "Setup coding workspace", "Take screenshot", "Mute volume"],
            start=4,
        ):
            ctk.CTkButton(
                side_panel,
                text=label,
                height=38,
                corner_radius=10,
                fg_color=COLORS["panel_alt"],
                hover_color=COLORS["bg_alt"],
                border_width=1,
                border_color=COLORS["panel_border"],
                text_color=COLORS["text"],
                font=ctk.CTkFont(size=13),
                command=lambda value=label: self.run_command(value),
            ).grid(row=row, column=0, sticky="ew", padx=16, pady=5)

    def append_chat(self, speaker: str, text: str) -> None:
        self.chat_box.configure(state="normal")
        prefix = "YOU" if speaker == "You" else "JARVIS"
        color = COLORS["accent"] if speaker == "Jarvis" else COLORS["info"]
        self.chat_box.insert("end", f" {prefix}  ", "tag_prefix")
        self.chat_box.tag_config("tag_prefix", foreground=color, font=ctk.CTkFont(size=12, weight="bold"))
        self.chat_box.insert("end", f"{text}\n\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")

    def submit_text(self) -> None:
        text = self.command_entry.get().strip()
        if not text:
            return
        self.command_entry.delete(0, "end")
        self.run_command(text)

    def run_command(self, text: str) -> None:
        self.append_chat("You", text)
        threading.Thread(target=self.assistant.execute_text, args=(text,), daemon=True).start()

    def push_to_talk(self) -> None:
        threading.Thread(target=self.assistant.push_to_talk, daemon=True).start()

    def toggle_listener(self) -> None:
        if self.listen_switch.get():
            self.assistant.start_listening()
        else:
            self.assistant.stop_listening()

    def toggle_mode(self) -> None:
        self.assistant.set_continuous_mode(bool(self.mode_switch.get()))

    def confirm_action(self, message: str) -> bool:
        return messagebox.askyesno("Confirm Jarvis Action", message)

    def _poll_events(self) -> None:
        self.assistant.events.drain(self._handle_event)
        self.after(100, self._poll_events)

    def _handle_event(self, event_name: str, payload: object) -> None:
        if event_name == "status":
            self.status_label.configure(text=str(payload))
            if "listen" in str(payload).lower():
                self.status_dot.configure(text_color=COLORS["danger"])
                self.status_label.configure(text_color=COLORS["danger"])
            elif "think" in str(payload).lower():
                self.status_dot.configure(text_color=COLORS["accent"])
                self.status_label.configure(text_color=COLORS["accent"])
            else:
                self.status_dot.configure(text_color=COLORS["muted_dim"])
                self.status_label.configure(text_color=COLORS["muted"])
        elif event_name == "user_text":
            self.append_chat("You", str(payload))
        elif event_name == "assistant_text":
            self.append_chat("Jarvis", str(payload))

    def on_close(self) -> None:
        self.assistant.shutdown()
        self.destroy()


def run() -> None:
    app = JarvisApp()
    app.mainloop()
