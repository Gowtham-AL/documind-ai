import base64
from pathlib import Path

import streamlit as st

from documents import chunk, search
from llm import stream_answer

st.set_page_config(page_title="DocuMind AI", page_icon="📄")
ASSETS = Path(__file__).parent / "assets"
AVATARS = {"user": str(ASSETS / "user.png"), "assistant": str(ASSETS / "logo.png")}
LOGO = base64.b64encode((ASSETS / "logo.png").read_bytes()).decode()

st.markdown("""
<style>
.stApp {background: #fbf5e9; color: #3b1f24;}
.block-container {max-width: 760px; padding-top: 3rem;}
header[data-testid="stHeader"] {background: transparent;}
footer {visibility: hidden;}
[data-testid="stSidebar"] {background: #f3e8d3; border-right: 2px solid #7b1e2b;}
[data-testid="stChatMessage"] {background: #fffdf7; border: 1px solid #e6d5b8;
  border-left: 4px solid #7b1e2b; border-radius: 14px; padding: 1rem;}
.stButton button {width: 100%; border: none; border-radius: 999px;
  background: #7b1e2b; color: #fbf5e9;}
.stButton button:hover {background: #5c121d; color: #ffffff;}
.brand {text-align: center; margin-bottom: 2rem; padding: 1.5rem; border-radius: 18px;
  background: linear-gradient(135deg, #5c0f1f, #8e1b32);}
.brand h1 {color: #fbf5e9; font-size: 2.1rem; margin: 0;}
.brand p {color: #f3e8d3; margin: 0;}
</style>
<div class="brand"><img src="data:image/png;base64,LOGO_DATA" width="72" alt="logo"><h1>DocuMind AI</h1><p>Ask questions about your documents</p></div>
""".replace("LOGO_DATA", LOGO), unsafe_allow_html=True)
st.session_state.setdefault("messages", [])


@st.cache_data(show_spinner=False)
def load(name: str, data: bytes):
    return chunk(name, data)


with st.sidebar:
    st.subheader("Your documents")
    files = st.file_uploader(
        "Upload documents", label_visibility="collapsed", type=["pdf", "docx", "txt", "md"],
        accept_multiple_files=True,
    )
    if st.button("Clear chat"):
        st.session_state.messages = []

chunks = []
for f in files or []:
    try:
        found = load(f.name, f.getvalue())
        if not found:
            st.sidebar.warning(f"No text found in {f.name} (scanned PDF?)")
        chunks += found
    except Exception as e:
        st.sidebar.error(f"Couldn't read {f.name}: {e}")

for m in st.session_state.messages:
    st.chat_message(m["role"], avatar=AVATARS[m["role"]]).markdown(m["content"])

if not chunks:
    st.image(str(ASSETS / "welcome.png"))
    st.info("Upload a PDF, DOCX, TXT or MD file in the sidebar to begin.")

if question := st.chat_input("Ask about your documents", disabled=not chunks):
    st.chat_message("user", avatar=AVATARS["user"]).markdown(question)
    # Include the previous question so follow-ups still retrieve well
    previous = [m["content"] for m in st.session_state.messages if m["role"] == "user"]
    hits = search(chunks, " ".join(previous[-1:] + [question]))
    with st.chat_message("assistant", avatar=AVATARS["assistant"]):
        try:
            answer = st.write_stream(
                stream_answer(st.session_state.messages, question, hits)
            )
        except Exception as e:
            st.error(f"Request failed: {e}")
            st.stop()
        with st.expander("Sources"):
            for i, h in enumerate(hits, 1):
                st.caption(f"[{i}] {h['source']}")
                st.text(h["text"][:400])
    st.session_state.messages += [
        {"role": "user", "content": question},
        {"role": "assistant", "content": answer},
    ]
