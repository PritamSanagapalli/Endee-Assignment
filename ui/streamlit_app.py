import streamlit as st
import requests
import os
from typing import List

# Configuration
API_URL = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="ScholarAI - Research Paper Assistant", layout="wide")

# Custom CSS for a clean look
st.markdown("""
    <style>
    .main {
        background-color: #f5f7f9;
    }
    .stButton>button {
        width: 100%;
    }
    .source-box {
        background-color: #e1e4e8;
        padding: 10px;
        border-radius: 5px;
        margin-bottom: 5px;
        font-size: 0.8em;
    }
    </style>
    """, unsafe_allow_html=True)

st.title("🎓 ScholarAI - Research Paper Assistant")

# Sidebar
with st.sidebar:
    st.header("📤 Upload Papers")
    uploaded_files = st.file_uploader("Choose PDF files", type="pdf", accept_multiple_files=True)
    if uploaded_files:
        if st.button("Index Papers"):
            for uploaded_file in uploaded_files:
                # Check if already indexed
                if "papers" in st.session_state and any(p["name"] == uploaded_file.name for p in st.session_state.papers):
                    st.warning(f"Skipping {uploaded_file.name}: Already indexed.")
                    continue
                    
                with st.spinner(f"Indexing {uploaded_file.name}..."):
                    try:
                        files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                        response = requests.post(f"{API_URL}/upload", files=files, timeout=60)
                        if response.status_code == 200:
                            st.success(f"Indexed: {uploaded_file.name}")
                            if "papers" not in st.session_state:
                                st.session_state.papers = []
                            st.session_state.papers.append({
                                "id": response.json()["paper_id"],
                                "name": uploaded_file.name
                            })
                        else:
                            st.error(f"Failed to index {uploaded_file.name}: {response.text}")
                    except Exception as e:
                        st.error(f"Error indexing {uploaded_file.name}: {str(e)}")

    st.divider()
    
    st.header("📚 Your Papers")
    if "papers" in st.session_state and st.session_state.papers:
        selected_papers = st.multiselect(
            "Select papers to query",
            options=[p["id"] for p in st.session_state.papers],
            format_func=lambda x: next(p["name"] for p in st.session_state.papers if p["id"] == x),
            default=[p["id"] for p in st.session_state.papers]
        )
    else:
        st.info("No papers indexed yet.")
        selected_papers = []

    st.divider()
    
    st.header("⚙️ Settings")
    model_options = {
        "Ollama (Llama 3.2)": "llama3.2",
        "Gemini 2.0 Flash": "gemini-2.0-flash",
        "Gemini 1.5 Flash": "gemini-1.5-flash",
        "Claude 3.5 Sonnet": "claude-3-5-sonnet-20240620",
        "GPT-4o": "gpt-4o"
    }
    selected_model_name = st.selectbox("Model", list(model_options.keys()))
    selected_model_id = model_options[selected_model_name]
    top_k = st.slider("Number of sources", 1, 10, 5)

# Main Chat Area
if "messages" not in st.session_state:
    st.session_state.messages = []

# If no papers are indexed, show a welcome message
if "papers" not in st.session_state or not st.session_state.papers:
    st.info("👋 Welcome to ScholarAI! To get started, please upload a research paper (PDF) using the sidebar on the left. Once indexed, you can ask questions about its content.")
    
    st.markdown("""
    ### 🛠️ How it works:
    1. **Upload**: Drag and drop a PDF into the sidebar.
    2. **Index**: Click 'Index Paper' to process and store it in the **Endee Vector Database**.
    3. **Ask**: Type your question in the chat box below.
    4. **Source**: ScholarAI will retrieve the most relevant sections and answer your query with citations.
    """)
else:
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "sources" in message:
                with st.expander("📚 Sources"):
                    for source in message["sources"]:
                        st.markdown(f"**{source.get('title', 'Unknown')}** - {source.get('section', 'N/A')}")
                        st.caption(source.get('text', '')[:200] + "...")

# Chat input
if prompt := st.chat_input("Ask me about your papers"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            payload = {
                "question": prompt,
                "paper_ids": selected_papers if selected_papers else None,
                "model": selected_model_id
            }
            try:
                response = requests.post(f"{API_URL}/query", json=payload)
                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    sources = data["sources"]
                    
                    st.markdown(answer)
                    with st.expander("📚 Sources"):
                        for source in sources:
                            st.markdown(f"**{source.get('title', 'Unknown')}** - {source.get('section', 'N/A')}")
                            st.caption(source.get('text', '')[:200] + "...")
                    
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "sources": sources
                    })
                else:
                    st.error(f"Error connecting to API (Status: {response.status_code}): {response.text}")
            except Exception as e:
                st.error(f"Connection Error: {e}")
