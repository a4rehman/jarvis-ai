# Jarvis AI Assistant

A premium, modular AI assistant. It ships as **two apps** that share the same
core engine:

1. **Web app (Streamlit)** — a premium, dark, streaming chat interface that runs
   anywhere, including **Streamlit Community Cloud**.
2. **Desktop app (Windows)** — a voice-enabled assistant with push-to-talk,
   wake word, text-to-speech, and local PC automation (open apps, control
   system, browse the web, and more).

Built with Python 3.10+, OpenAI / Anthropic, SQLite memory, and (for the desktop
app) CustomTkinter + SpeechRecognition.

## Live Demo

Deploy the web app to Streamlit Community Cloud:

1. Push this repository to GitHub (public repo needed for the free plan).
2. Go to [share.streamlit.io](https://share.streamlit.io) -> *New app*.
3. Pick the repo and branch. `streamlit_app.py` is auto-detected at the root.
4. Add your API keys under **Settings -> Secrets** using the keys in
   [`.streamlit/secrets.example.toml`](.streamlit/secrets.example.toml):

   ```toml
   AI_PROVIDER = "openai"
   OPENAI_API_KEY = "sk-..."
   OPENAI_MODEL = "gpt-4o-mini"
   ANTHROPIC_API_KEY = ""
   ANTHROPIC_MODEL = "claude-3-5-haiku-latest"
   ```

5. Click **Deploy**. That's it.

On the cloud, Jarvis runs as a full-featured AI chat companion. When you run the
same app locally on Windows (`streamlit run streamlit_app.py`), desktop commands
like *"open Chrome"* or *"take a screenshot"* are also enabled.

## Web App (Streamlit)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run streamlit_app.py
```

You can pass API keys via a local `.streamlit/secrets.toml`, a `.env` file, or
directly in the sidebar for the current session.

## Desktop App (Windows only)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-desktop.txt
Copy-Item .env.example .env   # then add one provider key
python main.py
```

If `PyAudio` fails to install, install a matching wheel or try:

```powershell
pip install pipwin
pipwin install pyaudio
```

For optional Playwright browser automation:

```powershell
playwright install chromium
```

Secrets stay out of git (`.env` and `.streamlit/secrets.toml` are ignored).

## Voice Examples (desktop)

- `Jarvis open Chrome`
- `Jarvis search Python tutorials`
- `Jarvis play Pasoori on YouTube`
- `Jarvis search laptop deals on Amazon`
- `Jarvis mute volume`
- `Jarvis take screenshot`
- `Jarvis setup coding workspace`
- `Jarvis explain recursion in simple words`

## Configuration

| Env var | Default | Purpose |
| --- | --- | --- |
| `AI_PROVIDER` | `openai` | `openai` or `anthropic` |
| `OPENAI_API_KEY` | | OpenAI key |
| `OPENAI_MODEL` | `gpt-4o-mini` | OpenAI model |
| `ANTHROPIC_API_KEY` | | Anthropic key |
| `ANTHROPIC_MODEL` | `claude-3-5-haiku-latest` | Claude model |
| `JARVIS_WAKE_WORD` | `jarvis` | Wake word for continuous listening |
| `JARVIS_VOICE_RATE` | `175` | TTS speech rate |
| `JARVIS_VOICE_VOLUME` | `1.0` | TTS volume |

## Folder Structure

```text
jarvis_ai/
├── streamlit_app.py        # Streamlit entry point
├── main.py                 # Desktop entry point
├── assistant/              # Shared core engine
│   ├── ai_chat.py          # OpenAI / Anthropic chat (with streaming)
│   ├── automation.py       # Apps, websites, searches, routines
│   ├── commands.py         # Command routing (local + AI)
│   ├── config.py           # Settings from .env / secrets
│   ├── core.py             # Desktop assistant orchestration
│   ├── memory.py           # SQLite conversation memory
│   ├── utils.py            # Logging, event bus, helpers
│   ├── voice.py            # Speech recognition + TTS
│   ├── wakeword.py         # Wake word detection
│   └── windows_control.py  # Guarded Windows system actions
├── web/                    # Streamlit UI
│   ├── config.py           # Secret resolution
│   ├── constants.py        # Models, suggestions, capabilities
│   ├── core.py             # Web Jarvis (chat + optional desktop mode)
│   └── ui.py               # Premium theme and components
├── gui/                    # Desktop UI (CustomTkinter)
├── .streamlit/
│   ├── config.toml         # Streamlit theme
│   └── secrets.example.toml
├── requirements.txt        # Web / cloud dependencies
├── requirements-desktop.txt# Desktop dependencies
└── README.md
```

## Testing

```powershell
python -m compileall assistant gui web streamlit_app.py
```

Manual smoke test for the desktop app:

1. Run `python main.py`.
2. Type `open notepad` and press Enter.
3. Click `Hold / Tap Mic` and say `open calculator`.
4. Enable `Continuous listener` and say `Jarvis open Gmail`.
5. Try `shutdown pc`; Jarvis should ask for confirmation before running it.

## Security

- API keys are read from `.env` or Streamlit secrets, never hard-coded.
- Destructive actions (shutdown, restart, recycle bin) always ask for
  confirmation.
- `database/` and secrets are git-ignored.
