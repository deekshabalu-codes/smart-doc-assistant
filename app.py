"""Smart Doc Assistant: the web page you see in your browser.

Run it with:  streamlit run app.py
"""

import streamlit as st

from src.config import get_settings
from src.document_loader import DocumentError, load_document, validate_text
from src.llm_client import friendly_error, make_client, stream_answer
from src.prompts import TASKS

st.set_page_config(page_title="Smart Doc Assistant", page_icon="📄")
settings = get_settings()

# ---- Sidebar: short explanation and current settings ----
with st.sidebar:
    st.header("About")
    st.write(
        "Upload a document or paste some text, pick what you want, "
        "and an AI model reads it for you."
    )
    st.caption(f"Model: `{settings.model}`")
    if not settings.api_key:
        st.info(
            "No ANTHROPIC_API_KEY in your .env file. The app will try your "
            "`ant auth login` sign-in instead."
        )

st.title("📄 Smart Doc Assistant")
st.write("Summarize, explain or ask questions about any document.")

# ---- Step 1: get the document ----
upload_tab, paste_tab = st.tabs(["Upload a file", "Paste text"])
with upload_tab:
    uploaded = st.file_uploader("Choose a .txt, .md or .pdf file", type=["txt", "md", "pdf"])
with paste_tab:
    pasted = st.text_area("Paste your text here", height=200)

# ---- Step 2: choose a task ----
task = st.radio(
    "What would you like?",
    options=list(TASKS),
    format_func=lambda key: TASKS[key]["label"],
    horizontal=True,
)
question = st.text_input("Your question") if task == "qa" else None

# ---- Step 3: run it ----
if st.button("Go", type="primary"):
    try:
        if uploaded is not None:
            document = load_document(uploaded.name, uploaded.getvalue())
        else:
            document = validate_text(pasted)  # warns if nothing was pasted

        if task == "qa" and not (question or "").strip():
            raise ValueError("Please type a question first.")

        client = make_client(settings.api_key)
        st.subheader(TASKS[task]["label"])
        # write_stream shows the answer word by word as it arrives.
        st.write_stream(stream_answer(client, settings.model, task, document, question))

    except (DocumentError, ValueError) as problem:
        st.warning(str(problem))
    except Exception as error:  # show a friendly message instead of a crash
        st.error(friendly_error(error))
