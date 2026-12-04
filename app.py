from hmac import compare_digest
from pathlib import Path

import streamlit as st
from pydantic import ValidationError

from rag import MAX_FILE_MB, answer, index_document
from settings import get_settings


st.set_page_config(page_title="JARVIS | Document Research", page_icon=":material/auto_awesome:")
st.html(Path(__file__).with_name("style.css"))


def render_answer(message: dict) -> None:
    if message.get("error"):
        st.error(message["text"])
        return
    st.markdown(message["text"])
    passages = message["passages"]
    if passages:
        with st.expander(f"Retrieved passages ({len(passages)})"):
            for index, passage in enumerate(passages, start=1):
                st.text(f"[{index}] {passage['source']}")
                st.text(passage["text"])
                if index < len(passages):
                    st.divider()


try:
    # Loading Streamlit secrets exports top-level values as environment variables.
    try:
        st.secrets.to_dict()
    except FileNotFoundError:
        pass
    settings = get_settings()
except ValidationError:
    st.error("Set QDRANT_URL in this project's .env or Streamlit Cloud secrets, then restart the app.")
    st.stop()

with st.container(key="hero"):
    st.html('<span class="jarvis-mark" aria-hidden="true">✦</span>')
    st.title("JARVIS")
    st.markdown("Ask your documents. Explore the passages behind each answer.")

password = settings.APP_PASSWORD.get_secret_value() if settings.APP_PASSWORD else ""
if not password:
    st.info("Set APP_PASSWORD in this project's .env or Streamlit Cloud secrets to open the workspace.")
    st.stop()

if not st.session_state.get("signed_in"):
    with st.form("sign_in", clear_on_submit=True):
        entered = st.text_input("Workspace password", type="password")
        if st.form_submit_button("Open workspace", type="primary"):
            if compare_digest(entered.encode(), password.encode()):
                st.session_state.signed_in = True
                st.rerun()
            st.error("Incorrect workspace password.")
    st.stop()

if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.markdown("### Knowledge base")
    st.caption("Qdrant collection")
    st.text(settings.COLLECTION_NAME)
    st.caption("Answer model")
    st.text(settings.GEMINI_MODEL)
    st.divider()
    if st.button("Clear chat", icon=":material/delete:", width="stretch"):
        st.session_state.messages = []
    if st.button("Sign out", icon=":material/logout:", width="stretch"):
        for key in ("signed_in", "messages", "pending_question"):
            st.session_state.pop(key, None)
        st.rerun()

with st.expander("Index documents", icon=":material/upload_file:"):
    with st.form("index_documents", clear_on_submit=True):
        uploads = st.file_uploader(
            "Documents to index",
            type=["pdf", "txt", "md"],
            accept_multiple_files=True,
            max_upload_size=MAX_FILE_MB,
            help="PDF, TXT, or Markdown. Up to 20 MB per file.",
        )
        submitted = st.form_submit_button("Index in Qdrant", type="primary")
    if submitted:
        if not uploads:
            st.warning("Choose at least one document to index.")
        for upload in uploads:
            with st.spinner(f"Indexing {upload.name}…"):
                try:
                    count = index_document(upload.name, upload.getvalue())
                except ValueError as exc:
                    st.error(f"{upload.name} — {exc}")
                except Exception as exc:
                    st.error(
                        f"{upload.name} — Indexing failed ({type(exc).__name__}). "
                        "Check the collection and credentials, then retry the upload."
                    )
                else:
                    st.success(f"{upload.name} — {count} passages indexed.")

if not settings.GOOGLE_API_KEY:
    st.info("Set GOOGLE_API_KEY in this project's .env or Streamlit Cloud secrets to enable chat.")
    st.stop()

starter = None
if not st.session_state.messages:
    st.markdown("#### Start with a question")
    summary, findings = st.columns(2)
    if summary.button("Summarize the document", icon=":material/summarize:", width="stretch"):
        starter = "Summarize the main topic and purpose of the indexed document."
    if findings.button("Explore the key findings", icon=":material/search:", width="stretch"):
        starter = "What are the main findings reported in the indexed document?"

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        if message["role"] == "assistant":
            render_answer(message)
        else:
            st.text(message["text"])

prompt = st.chat_input("Ask about your indexed documents", max_chars=2000)
question = (prompt or starter or "").strip()
if question:
    # Remove the starter buttons before displaying the first exchange.
    st.session_state.messages.append({"role": "user", "text": question})
    st.session_state.pending_question = question
    st.rerun()

pending = st.session_state.pop("pending_question", None)
if pending:
    with st.chat_message("assistant"):
        with st.spinner("Searching Qdrant and drafting an answer…"):
            try:
                response, passages = answer(pending)
            except Exception as exc:
                message = {
                    "role": "assistant",
                    "text": (
                        f"Couldn't answer this question ({type(exc).__name__}). "
                        "Check your Qdrant and Gemini settings, then try again."
                    ),
                    "error": True,
                }
            else:
                message = {"role": "assistant", "text": response, "passages": passages}
        st.session_state.messages.append(message)
        render_answer(message)
