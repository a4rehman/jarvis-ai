from __future__ import annotations

from typing import Any

import streamlit as st

from web.constants import ANTHROPIC_MODELS, CAPABILITIES, OPENAI_MODELS, SUGGESTIONS
from web.core import WebJarvis

_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@500;700;900&family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
}

.stApp {
    background:
        radial-gradient(1100px 520px at 12% -10%, rgba(245, 194, 66, 0.10), transparent 55%),
        radial-gradient(900px 480px at 95% 0%, rgba(40, 215, 255, 0.07), transparent 55%),
        linear-gradient(180deg, #060a12 0%, #0a1120 45%, #060a12 100%);
    color: #eaf2fb;
}

[data-testid="stHeader"] { background: transparent; }
#MainMenu { visibility: hidden; }
footer { visibility: hidden; }

[data-testid="stMainBlockContainer"] {
    max-width: 1160px;
    padding-top: 1.2rem;
    padding-bottom: 3rem;
}

::-webkit-scrollbar { width: 10px; height: 10px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255, 255, 255, 0.12); border-radius: 8px; }
::-webkit-scrollbar-thumb:hover { background: rgba(245, 194, 66, 0.35); }

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, rgba(12, 17, 29, 0.96), rgba(6, 10, 18, 0.98));
    border-right: 1px solid rgba(255, 255, 255, 0.06);
}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap: 0.5rem; }
[data-testid="stSidebar"] hr { border-color: rgba(255, 255, 255, 0.08); }

.sb-brand { display: flex; align-items: center; gap: 12px; padding: 10px 2px 14px; }
.sb-orb {
    width: 44px; height: 44px; border-radius: 50%; flex-shrink: 0;
    background: radial-gradient(circle at 32% 30%, #ffe9a8, #f5c242 48%, #6b4700);
    box-shadow: 0 0 18px rgba(245, 194, 66, 0.45);
}
.sb-name {
    font-family: 'Orbitron', sans-serif; font-weight: 700; font-size: 17px;
    color: #ffd166; letter-spacing: 3px;
}
.sb-tag { font-size: 11px; color: #8ea3b6; }

.stButton > button,
.stDownloadButton > button {
    width: 100%;
    border: 1px solid rgba(245, 194, 66, 0.35);
    background: linear-gradient(135deg, rgba(245, 194, 66, 0.14), rgba(255, 209, 102, 0.04));
    color: #ffd166;
    font-weight: 600;
    border-radius: 12px;
    transition: all 0.2s ease;
}
.stButton > button:hover,
.stDownloadButton > button:hover {
    border-color: #ffd166;
    background: linear-gradient(135deg, rgba(245, 194, 66, 0.30), rgba(255, 209, 102, 0.10));
    transform: translateY(-1px);
    box-shadow: 0 8px 24px rgba(245, 194, 66, 0.22);
}
.stButton > button:active,
.stDownloadButton > button:active { transform: translateY(0); }

[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
    color: #eaf2fb;
}
[data-testid="stTextInput"] input:focus {
    border-color: #f5c242;
    box-shadow: 0 0 0 2px rgba(245, 194, 66, 0.15);
}

[data-testid="stSelectbox"] > div > div {
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 12px;
}
[data-testid="stSelectbox"] div[data-baseweb="select"] > div { border: none; }

[data-testid="stExpander"] {
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    background: rgba(255, 255, 255, 0.02);
}
[data-testid="stExpander"] summary { color: #eaf2fb; font-weight: 600; }

[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.07);
    border-radius: 16px;
    padding: 12px 16px;
    margin-bottom: 10px;
}
[data-testid="stChatMessage"]:has([data-testid="chatAvatarContainer-user"]) {
    border-color: rgba(245, 194, 66, 0.40);
    background: linear-gradient(135deg, rgba(245, 194, 66, 0.10), rgba(255, 255, 255, 0.02));
}
[data-testid="chatAvatarContainer-assistant"] span,
[data-testid="chatAvatarContainer-user"] span {
    background: rgba(245, 194, 66, 0.12) !important;
    border: 1px solid rgba(245, 194, 66, 0.30);
}

[data-testid="stChatInput"] { background: transparent; border: none; }
[data-testid="stChatInput"] textarea {
    background: rgba(255, 255, 255, 0.04) !important;
    border: 1px solid rgba(255, 255, 255, 0.14) !important;
    border-radius: 16px !important;
    color: #eaf2fb !important;
}
[data-testid="stChatInput"] textarea:focus {
    border-color: #f5c242 !important;
    box-shadow: 0 0 0 2px rgba(245, 194, 66, 0.15) !important;
}

.hero { display: flex; align-items: center; gap: 26px; padding: 18px 6px 8px; }
.orb {
    width: 92px; height: 92px; border-radius: 50%; position: relative; flex-shrink: 0;
    background: radial-gradient(circle at 32% 28%, #fff3c9, #f5c242 46%, #7a5200);
    animation: orbPulse 3s ease-in-out infinite;
}
@keyframes orbPulse {
    0%, 100% { box-shadow: 0 0 0 0 rgba(245, 194, 66, 0.45), 0 0 28px rgba(245, 194, 66, 0.30); }
    50% { box-shadow: 0 0 0 14px rgba(245, 194, 66, 0), 0 0 56px rgba(245, 194, 66, 0.55); }
}
.hero-title {
    font-family: 'Orbitron', sans-serif; font-weight: 900; font-size: 44px; letter-spacing: 6px;
    background: linear-gradient(90deg, #ffe9a8, #f5c242 40%, #c98a00);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    line-height: 1.1;
}
.hero-sub { color: #8ea3b6; font-size: 15px; margin-top: 6px; }
.badges { display: flex; gap: 10px; margin-top: 14px; flex-wrap: wrap; }
.badge {
    font-size: 12px; font-weight: 600; color: #b9c4d4;
    border: 1px solid rgba(255, 255, 255, 0.12);
    background: rgba(255, 255, 255, 0.04);
    padding: 5px 12px; border-radius: 999px;
}
.badge.online { color: #34d399; border-color: rgba(52, 211, 153, 0.4); }
.badge.offline { color: #ffb3c2; border-color: rgba(255, 92, 124, 0.4); }
.badge .dot {
    display: inline-block; width: 7px; height: 7px; border-radius: 50%;
    background: #34d399; margin-right: 6px; animation: blink 1.6s infinite;
}
.badge.offline .dot { background: #ff5c7c; }
@keyframes blink { 50% { opacity: 0.35; } }

.metric {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 14px;
    padding: 14px 18px;
}
.metric .m-label {
    font-size: 11px; letter-spacing: 1.5px; text-transform: uppercase; color: #8ea3b6;
}
.metric .m-value { font-size: 25px; font-weight: 800; color: #eaf2fb; margin-top: 4px; }
.metric .m-sub { font-size: 12px; color: #5d7184; margin-top: 2px; }

.cap-grid {
    display: grid; grid-template-columns: repeat(auto-fill, minmax(210px, 1fr)); gap: 10px; margin-top: 6px;
}
.cap-chip {
    background: rgba(255, 255, 255, 0.03);
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 12px;
    padding: 10px 12px;
}
.cap-chip .t { font-weight: 700; color: #ffd166; font-size: 13px; }
.cap-chip .d { color: #8ea3b6; font-size: 12px; margin-top: 2px; }

.config-banner {
    border: 1px solid rgba(255, 92, 124, 0.35);
    background: rgba(255, 92, 124, 0.08);
    color: #ffb3c2;
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 13px;
    margin: 12px 0;
}
.config-banner code {
    color: #ffe9a8;
    background: rgba(255, 255, 255, 0.06);
    padding: 1px 6px;
    border-radius: 6px;
}

.local-banner {
    border: 1px solid rgba(52, 211, 153, 0.35);
    background: rgba(52, 211, 153, 0.08);
    color: #a7f3d0;
    border-radius: 12px;
    padding: 12px 14px;
    font-size: 13px;
    margin: 12px 0;
}

.footer { margin-top: 46px; text-align: center; color: #4c5b6e; font-size: 12px; }
.footer b { color: #ffd166; }
"""


def apply_css() -> None:
    st.markdown(f"<style>{_CSS}</style>", unsafe_allow_html=True)


def sidebar_brand() -> None:
    st.sidebar.markdown(
        """
        <div class="sb-brand">
            <div class="sb-orb"></div>
            <div>
                <div class="sb-name">JARVIS</div>
                <div class="sb-tag">AI Companion</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.sidebar.markdown("---")


def render_sidebar(jarvis: WebJarvis) -> dict[str, Any]:
    sidebar_brand()

    base = jarvis.settings
    default_provider = base.ai_provider if base.ai_provider in {"openai", "anthropic"} else "openai"
    provider = st.sidebar.selectbox(
        "AI Provider",
        ["openai", "anthropic"],
        index=0 if default_provider == "openai" else 1,
    )

    models = OPENAI_MODELS if provider == "openai" else ANTHROPIC_MODELS
    default_model = base.openai_model if provider == "openai" else base.anthropic_model
    default_index = models.index(default_model) if default_model in models else len(models) - 1
    choice = st.sidebar.selectbox("Model", models, index=default_index)
    model = st.sidebar.text_input("Custom model", value="" if choice != "Custom model..." else default_model)
    if not model:
        model = default_model if choice == "Custom model..." else choice

    st.sidebar.markdown("---")
    st.sidebar.markdown("**API Keys**")
    has_openai_secret = bool(base.openai_api_key)
    has_anthropic_secret = bool(base.anthropic_api_key)
    openai_key = st.sidebar.text_input(
        "OpenAI key (optional)",
        type="password",
        placeholder="Loaded from secrets" if has_openai_secret else "sk-...",
    )
    anthropic_key = st.sidebar.text_input(
        "Anthropic key (optional)",
        type="password",
        placeholder="Loaded from secrets" if has_anthropic_secret else "sk-ant-...",
    )

    allow_local = False
    if jarvis.local_available:
        st.sidebar.markdown("---")
        allow_local = st.sidebar.checkbox("Enable desktop commands", value=False)

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        f"<div class='badge'>Wake word: {base.wake_word}</div>",
        unsafe_allow_html=True,
    )

    if st.sidebar.button("Reset all memory"):
        jarvis.reset_conversation()
        st.session_state.messages = []
        st.rerun()

    chat_text = "\n\n".join(f"{m['role'].upper()}: {m['content']}" for m in st.session_state.messages)
    if chat_text:
        st.sidebar.download_button(
            "Export conversation",
            data=chat_text,
            file_name="jarvis-chat.txt",
            mime="text/plain",
        )

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "Running on **Windows?** You get desktop automation too. On the cloud, "
        "Jarvis runs as a full-featured AI chat companion.",
    )

    return {
        "provider": provider,
        "model": model,
        "openai_key": openai_key,
        "anthropic_key": anthropic_key,
        "allow_local": allow_local,
    }


def hero(status: str, mode: str) -> None:
    online = status.lower() == "online"
    badge_class = "online" if online else "offline"
    st.markdown(
        f"""
        <div class="hero">
            <div class="orb"></div>
            <div>
                <div class="hero-title">JARVIS</div>
                <div class="hero-sub">Your intelligent companion, always ready.</div>
                <div class="badges">
                    <span class="badge {badge_class}"><span class="dot"></span>{status}</span>
                    <span class="badge">{mode}</span>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def config_banner() -> None:
    st.markdown(
        """
        <div class="config-banner">
            <b>No AI provider configured yet.</b> Add a key in the sidebar for this session, or set it up
            permanently. On Streamlit Cloud, add a secret like
            <code>OPENAI_API_KEY</code> (see <code>.streamlit/secrets.example.toml</code>).
        </div>
        """,
        unsafe_allow_html=True,
    )


def local_banner(enabled: bool) -> None:
    state = "Desktop commands enabled" if enabled else "Desktop commands available - enable them in the sidebar"
    st.markdown(f'<div class="local-banner">{state}</div>', unsafe_allow_html=True)


def metrics(messages: int, commands: int, provider: str, model: str) -> None:
    cols = st.columns(4)
    rows = [
        ("Messages", str(messages), "stored in memory"),
        ("Commands", str(commands), "logged locally"),
        ("Provider", provider.title(), "AI engine"),
        ("Model", model, "active model"),
    ]
    for col, (label, value, sub) in zip(cols, rows):
        with col:
            st.markdown(
                f"<div class='metric'><div class='m-label'>{label}</div>"
                f"<div class='m-value'>{value}</div><div class='m-sub'>{sub}</div></div>",
                unsafe_allow_html=True,
            )


def suggestion_chips() -> None:
    cols = st.columns(len(SUGGESTIONS))
    for col, text in zip(cols, SUGGESTIONS):
        if col.button(text, use_container_width=True):
            st.session_state["_pending_input"] = text


def capabilities() -> None:
    with st.expander("What can Jarvis do?"):
        chips = "".join(
            f"<div class='cap-chip'><div class='t'>{title}</div><div class='d'>{desc}</div></div>"
            for title, desc in CAPABILITIES
        )
        st.markdown(f"<div class='cap-grid'>{chips}</div>", unsafe_allow_html=True)


def footer() -> None:
    st.markdown(
        "<div class='footer'>JARVIS <b>&#9679;</b> premium AI companion &nbsp;|&nbsp; memory is stored in a local "
        "SQLite database</div>",
        unsafe_allow_html=True,
    )
