import streamlit as st
from core.orchestrator import ChatbotOrchestrator

st.set_page_config(page_title="Agentic AI Chatbot", page_icon="🤖")
st.title("🤖 Python Agentic AI Chatbot")
st.caption("Stage 1 — Supervisor • Reasoning • Memory • Calculator")
if "bot" not in st.session_state:
    st.session_state.bot = ChatbotOrchestrator()
if "history" not in st.session_state:
    st.session_state.history = []
st.info("Mode: " + ("Google Gemini" if st.session_state.bot.ai_enabled else "Local demo"))
for item in st.session_state.history:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
prompt = st.chat_input("Ask a question...")
if prompt:
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    answer = st.session_state.bot.run(prompt)
    st.session_state.history.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
if st.button("Clear chat"):
    st.session_state.history = []
    st.session_state.bot = ChatbotOrchestrator()
    st.rerun()
