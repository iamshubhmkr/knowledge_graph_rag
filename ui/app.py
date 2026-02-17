import streamlit as st
import asyncio
import pandas as pd
import json
# Must adjust python path to allow imports from src
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.agent.graph import build_agent_graph

st.set_page_config(page_title="NeuroSQL Enterprise", layout="wide")
st.title("🧠 NeuroSQL: Enterprise Edition")

# Initialize Session State
if "agent" not in st.session_state:
    st.session_state.agent = asyncio.run(build_agent_graph())
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display History
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.write(msg["content"])
        if "data" in msg:
            st.dataframe(pd.DataFrame(json.loads(msg["data"])))
        if "trace" in msg:
            with st.expander("Agent Trace"):
                for t in msg["trace"]:
                    st.write(f"- {t}")

# User Input
query = st.chat_input("Ask a data question (e.g., Show me all orders for Alice)")

if query:
    st.session_state.messages.append({"role": "user", "content": query})
    with st.chat_message("user"):
        st.write(query)

    with st.chat_message("assistant"):
        status_container = st.status("Processing...", expanded=True)
        
        inputs = {"question": query, "retries": 0, "trace": []}
        full_trace = []
        final_data = None
        
        # Stream Graph
        for output in st.session_state.agent.stream(inputs):
            for node, state in output.items():
                if "trace" in state:
                    new_logs = state["trace"]
                    full_trace.extend(new_logs)
                    for log in new_logs:
                        status_container.write(f"🔹 {log}")
                
                if "data_result" in state and state["data_result"]:
                    final_data = state["data_result"]

        status_container.update(label="Done", state="complete", expanded=False)
        
        # Display Result
        if final_data:
            st.success("Query Successful")
            df = pd.DataFrame(json.loads(final_data))
            st.dataframe(df)
            st.session_state.messages.append({
                "role": "assistant", 
                "content": "Here is the data:", 
                "data": final_data,
                "trace": full_trace
            })
        else:
            st.error("Failed to retrieve data.")