import streamlit as st
import pandas as pd
import os
import glob
from dotenv import load_dotenv
from agent import create_csv_agent
from langchain_core.messages import HumanMessage, AIMessage

# Load environment variables
load_dotenv()

st.set_page_config(page_title="CSV Data Analyst Agent", layout="wide")

st.title("CSV Data Analyst Agent 📊")
st.markdown("Upload your CSV file and ask questions in plain English!")

# Ensure outputs directory exists
os.makedirs("outputs", exist_ok=True)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []
if "df" not in st.session_state:
    st.session_state.df = None
if "filename" not in st.session_state:
    st.session_state.filename = None

def clear_session():
    """Clears uploaded file, chat history, and visual outputs."""
    st.session_state.messages = []
    st.session_state.df = None
    st.session_state.filename = None
    files = glob.glob("outputs/*.png")
    for f in files:
        try:
            os.remove(f)
        except Exception:
            pass

# Sidebar Operations
with st.sidebar:
    st.header("Actions")
    if st.button("🧹 Clear Conversation & Data"):
        clear_session()
        st.success("Session cleared.")
        st.rerun()
        
    st.header("Example Questions")
    st.markdown("Try asking:")
    examples = [
        "What are the key statistics of this dataset?",
        "Show me a bar chart of the top 10 categories.",
        "Are there any missing values in this file?",
        "What is the correlation between numerical columns?",
        "Group by category and show the sum of values."
    ]
    for ex in examples:
        if st.button(ex):
            st.session_state.example_query = ex

# File Uploader component
if st.session_state.df is None:
    uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"], accept_multiple_files=False)
    if uploaded_file is not None:
        if uploaded_file.size > 50 * 1024 * 1024:
            st.error("File is too large! Maximum allowed size is 50 MB.")
        else:
            try:
                # Handle different encodings
                try:
                    df = pd.read_csv(uploaded_file, encoding='utf-8')
                except UnicodeDecodeError:
                    uploaded_file.seek(0)
                    df = pd.read_csv(uploaded_file, encoding='latin-1')
                    
                st.session_state.df = df
                st.session_state.filename = uploaded_file.name
                
                # Clear legacy state automatically on new upload
                st.session_state.messages = []
                for f in glob.glob("outputs/*.png"):
                    try:
                        os.remove(f)
                    except:
                        pass
                        
                st.success(f"Successfully loaded {uploaded_file.name}")
                st.rerun()
            except Exception as e:
                st.error(f"Error parsing CSV: {str(e)}")

# Chat Interface when data is loaded
if st.session_state.df is not None:
    # Top-level Data Preview Expander
    with st.expander("🔍 Data Preview", expanded=False):
        df = st.session_state.df
        st.write(f"**Shape:** {df.shape[0]} rows, {df.shape[1]} columns")
        st.write(f"**Missing values:** {df.isnull().sum().sum()}")
        st.dataframe(df.head(20))
        
    # Render historic messages and charts
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            if msg.get("chart"):
                st.image(msg["chart"])
                
    # Setup prompt from input or sidebar click
    prompt = st.chat_input("Ask a question about your data...")
    if "example_query" in st.session_state:
        prompt = st.session_state.example_query
        del st.session_state.example_query
        
    if prompt:
        # Basic validation for API Key
        if not os.getenv("GOOGLE_API_KEY") or os.getenv("GOOGLE_API_KEY") == "YOUR_GOOGLE_API_KEY_HERE":
            st.error("Missing GOOGLE_API_KEY. Please add it to your .env file!")
            st.stop()
            
        # Register user's query
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
            
        with st.chat_message("assistant"):
            with st.spinner("Analyzing data and generating response..."):
                agent_executor = create_csv_agent(st.session_state.df, st.session_state.filename)
                
                # Snapshot outputs before execution to detect newly saved charts
                existing_charts = set(glob.glob("outputs/*.png"))
                
                try:
                    # Convert dict messages to LangChain compatible objects
                    chat_history = []
                    for m in st.session_state.messages[:-1]: 
                        if m["role"] == "user":
                            chat_history.append(HumanMessage(content=m["content"]))
                        else:
                            chat_history.append(AIMessage(content=m["content"]))
                            
                    # Invoke Agent via LangGraph Langchain
                    messages = chat_history + [HumanMessage(content=prompt)]
                    
                    response = agent_executor.invoke({"messages": messages}, config={"recursion_limit": 10})
                    
                    raw_content = response["messages"][-1].content
                    if isinstance(raw_content, list):
                        answer = "".join([part.get("text", "") for part in raw_content if isinstance(part, dict) and "text" in part])
                    else:
                        answer = str(raw_content)
                    
                    # Check for a newly generated chart
                    new_charts = set(glob.glob("outputs/*.png")) - existing_charts
                    chart_path = list(new_charts)[0] if new_charts else None
                    
                    st.markdown(answer)
                    if chart_path:
                        st.image(chart_path)
                        
                    # Save AI message to state
                    st.session_state.messages.append({"role": "assistant", "content": answer, "chart": chart_path})
                
                except Exception as e:
                    st.error(f"Agent Execution Error: {str(e)}")
