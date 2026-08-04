from __future__ import annotations

import logging

import streamlit as st

import web.ui as ui
from web.config import resolve_settings
from web.constants import GREETING
from web.core import WebJarvis

logging.basicConfig(level=logging.INFO)

st.set_page_config(
    page_title="JARVIS AI",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource(show_spinner=False)
def get_jarvis() -> WebJarvis:
    return WebJarvis(resolve_settings())


def init_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages = [{"role": "assistant", "content": GREETING}]
    if "_pending_input" not in st.session_state:
        st.session_state["_pending_input"] = None


def is_configured(jarvis: WebJarvis) -> bool:
    settings = jarvis.settings
    if settings.ai_provider == "anthropic":
        return bool(settings.anthropic_api_key)
    return bool(settings.openai_api_key)


def run_turn(jarvis: WebJarvis, text: str, allow_local: bool) -> None:
    text = text.strip()
    if not text:
        return
    st.session_state.messages.append({"role": "user", "content": text})
    with st.chat_message("user"):
        st.markdown(text)

    local_response, ai_text = jarvis.process(text, allow_local=allow_local)
    if local_response is not None:
        with st.chat_message("assistant"):
            st.markdown(local_response)
        answer = local_response
    else:
        with st.chat_message("assistant"):
            answer = st.write_stream(jarvis.stream_reply(ai_text))

    st.session_state.messages.append({"role": "assistant", "content": answer})


def main() -> None:
    ui.apply_css()
    init_state()

    jarvis = get_jarvis()
    config = ui.render_sidebar(jarvis)
    jarvis.configure(config["provider"], config["openai_key"], config["anthropic_key"], config["model"])

    online = is_configured(jarvis)
    mode = "Chat" if not jarvis.local_available else "Chat + Desktop"
    ui.hero(status="Online" if online else "Setup needed", mode=mode)

    if not online:
        ui.config_banner()
    elif jarvis.local_available:
        ui.local_banner(config["allow_local"])

    counts = jarvis.memory.counts()
    active_model = (
        jarvis.settings.openai_model if jarvis.settings.ai_provider == "openai" else jarvis.settings.anthropic_model
    )
    ui.metrics(counts["messages"], counts["commands"], jarvis.settings.ai_provider, active_model)

    ui.capabilities()

    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    pending = st.session_state.get("_pending_input")
    st.session_state["_pending_input"] = None
    if pending is None:
        ui.suggestion_chips()

    prompt = st.chat_input("Ask Jarvis anything...")

    text = pending if pending else prompt
    if text:
        run_turn(jarvis, text, config["allow_local"])
        st.rerun()

    ui.footer()


main()
