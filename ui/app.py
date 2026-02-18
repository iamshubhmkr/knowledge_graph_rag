import streamlit as st
import asyncio
import pandas as pd
import json
import sys
import os
import logging

# --- Path Setup ---
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.abspath(os.path.join(current_dir, '..'))
if parent_dir not in sys.path:
    sys.path.append(parent_dir)

from src.agent.graph import build_agent_graph
from src.logger import setup_logger

logger = setup_logger("streamlit_ui")

st.set_page_config(page_title="NeuroSQL Enterprise", layout="wide")
st.title("🧠 NeuroSQL: Enterprise Edition")

@st.cache_resource
def get_agent():
    return asyncio.run(build_agent_graph())

if "agent" not in st.session_state:
    with st.spinner("Initializing..."):
        st.session_state.agent = get_agent()

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if msg.get("data"):
            st.dataframe(pd.DataFrame(json.loads(msg["data"])))
        if msg.get("trace"):
            with st.expander("Reasoning"):
                for t in msg["trace"]: st.write(f"- {t}")

query = st.chat_input("Ask a question...")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"): st.write(query)

    with st.chat_message("assistant"):
        status = st.status("Thinking...", expanded=True)
        inputs = {"question": query, "retries": 0, "trace": [], "error": None}
        final = None
        full_trace = []
        
        try:
            for output in st.session_state.agent.stream(inputs):
                for _, state in output.items():
                    if state.get("trace"):
                        for t in state["trace"]:
                            if t not in full_trace:
                                status.write(f"🔹 {t}")
                                full_trace.append(t)
                    final = state
            
            status.update(label="Done", state="complete", expanded=False)
            
            data_json = final.get("data_result")
            error = final.get("error")
            
            if data_json:
                content = "Query executed successfully."
                st.success(content)
                st.dataframe(pd.DataFrame(json.loads(data_json)))
            elif error:
                content = f"Error: {error}"
                st.error(content)
            else:
                content = "No data returned."
                st.warning(content)
                
            st.session_state.messages.append({
                "role": "assistant",
                "content": content,
                "data": data_json,
                "trace": full_trace
            })
            
        except Exception as e:
            st.error(f"Error: {e}")