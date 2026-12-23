import asyncio
import uuid
from pathlib import Path

import streamlit as st

import db
import rag
from agent import build_agent, run
from config import DATA_DIR

st.set_page_config(page_title="Study Planner", page_icon="📚")
st.title("📚 AI Study Planner")

if "agent" not in st.session_state:
    try:
        st.session_state.agent = build_agent()
    except Exception as error:
        st.error(f"Could not start the agent. Check your .env file. ({error})")
        st.stop()
    st.session_state.thread = str(uuid.uuid4())
    st.session_state.chat = []

for role, text, steps in st.session_state.chat:
    with st.chat_message(role):
        st.markdown(text)
        if steps:
            with st.expander("How I got there"):
                st.code("\n\n".join(steps), wrap_lines=True)

if prompt := st.chat_input("e.g. I have 3 hours a day, help me prepare for my exams"):
    st.session_state.chat.append(("user", prompt, []))
    with st.spinner("Thinking..."):
        answer, steps = asyncio.run(run(st.session_state.agent, prompt, st.session_state.thread))
    st.session_state.chat.append(("assistant", answer, steps))
    st.rerun()

with st.sidebar:
    st.header("Waiting for approval")
    for item in db.rows("SELECT * FROM pending"):
        st.write(f"**{item['action']}** {item['payload']}")
        yes, no = st.columns(2)
        if yes.button("Approve", key=f"y{item['id']}"):
            db.resolve(item["id"], True)
            st.rerun()
        if no.button("Reject", key=f"n{item['id']}"):
            db.resolve(item["id"], False)
            st.rerun()

    st.header("Tasks")
    st.dataframe(db.rows("SELECT * FROM tasks ORDER BY deadline"), hide_index=True)

    st.header("Lecture files")
    files = st.file_uploader("Add PDF, TXT or MD", type=["pdf", "txt", "md"], accept_multiple_files=True)
    if st.button("Rebuild index"):
        for file in files or []:
            (DATA_DIR / Path(file.name).name).write_bytes(file.getvalue())
        try:
            st.success(f"Indexed {rag.build_index()} chunks")
        except Exception as error:
            st.error(str(error))
