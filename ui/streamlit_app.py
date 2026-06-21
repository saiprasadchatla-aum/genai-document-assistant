"""
GenAI Document Assistant - Streamlit UI
"""
import streamlit as st
import requests
import os

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(
    page_title="GenAI Document Assistant",
    page_icon="📚",
    layout="wide"
)

st.title("📚 GenAI Document Assistant")
st.markdown("Upload documents and ask questions using AI-powered retrieval and reasoning.")

# Sidebar for document upload
with st.sidebar:
    st.header("📁 Upload Documents")
    st.markdown("Supported formats: PDF, TXT, CSV, Excel, JSON, YAML")
    
    uploaded_file = st.file_uploader(
        "Choose a file",
        type=["pdf", "txt", "csv", "xlsx", "xls", "json", "yaml", "yml"],
        help="Upload a document to add to the knowledge base"
    )
    
    if uploaded_file is not None:
        if st.button("Upload Document", type="primary"):
            with st.spinner(f"Uploading {uploaded_file.name}..."):
                try:
                    # Prepare file for upload
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                    
                    # Call FastAPI endpoint
                    response = requests.post(
                        f"{API_BASE_URL}/api/upload-document",
                        files=files
                    )
                    
                    if response.status_code == 200:
                        result = response.json()
                        st.success(f"✅ {result['message']}")
                        st.info(f"Uploaded: {result['filename']} at {result['upload_time']}")
                    else:
                        error_detail = response.json().get("detail", "Unknown error")
                        st.error(f"❌ Upload failed: {error_detail}")
                
                except requests.exceptions.ConnectionError:
                    st.error("❌ Cannot connect to API. Make sure the FastAPI server is running on port 8000.")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    st.divider()
    st.caption("💡 Start the API server with: `python main.py`")

# Main area for Q&A
st.header("💬 Ask Questions")

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message["role"] == "assistant" and "sources" in message and message["sources"]:
            with st.expander("📄 Sources"):
                for source in message["sources"]:
                    st.caption(source)

# Chat input
if question := st.chat_input("Ask a question about your documents..."):
    # Add user message to chat
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    
    # Get AI response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                # Call FastAPI endpoint
                response = requests.post(
                    f"{API_BASE_URL}/api/ask-question",
                    json={"question": question}
                )
                
                if response.status_code == 200:
                    result = response.json()
                    answer = result["answer"]
                    sources = result.get("sources", [])
                    
                    st.markdown(answer)
                    
                    if sources:
                        with st.expander("📄 Sources"):
                            for source in sources:
                                st.caption(source)
                    
                    # Add assistant message to chat
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "sources": sources
                    })
                else:
                    error_detail = response.json().get("detail", "Unknown error")
                    error_msg = f"❌ Error: {error_detail}"
                    st.error(error_msg)
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": error_msg,
                        "sources": []
                    })
            
            except requests.exceptions.ConnectionError:
                error_msg = "❌ Cannot connect to API. Make sure the FastAPI server is running on port 8000."
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "sources": []
                })
            except Exception as e:
                error_msg = f"❌ Error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_msg,
                    "sources": []
                })

# Clear chat button
if st.session_state.messages:
    if st.button("🗑️ Clear Chat History"):
        st.session_state.messages = []
        st.rerun()
