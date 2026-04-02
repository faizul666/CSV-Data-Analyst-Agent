# 🤖 CSV Data Analyst Agent

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-1.40+-FF4B4B.svg)
![LangChain](https://img.shields.io/badge/LangChain-0.3+-green.svg)
![Google Gemini](https://img.shields.io/badge/Gemini-2.5_Flash-orange.svg)

An AI-powered, autonomous data analysis agent built using **LangChain/LangGraph**, **Streamlit**, and **Google Gemini**. 
This agent allows you to upload any CSV dataset and start conversing with it in plain English. Under the hood, it writes and natively executes Pandas and Matplotlib Python code in a secure namespace to extract actionable insights and generate charts — all without any human intervention required for debugging!

---

## ✨ Key Features

- **Autonomous Agentic Loop (ReAct)**: Uses Reason + Act workflows to figure out exactly what data logic needs to be run to answer your question.
- **Self-Correcting Code Execution**: The agent runs its generated python code securely and captures the `stdout`. If its code throws an exception, the agent reads the error traceback, corrects its own code, and tries again (up to 3 times).
- **Dynamic Visualizations**: Automatically detects when a user wants a chart, instructs the agent to write the `matplotlib` rendering code, securely saves it to a local output folder, and embeds it natively inline in the Streamlit UI.
- **Conversational Memory**: Maintains the state of the conversation inside Streamlit, allowing for dynamic follow-up questions about the data schema or previous calculations.
- **Human-Readable Business Output**: Designed to strip away the technical, nested dictionaries and provide clear, simple business insights from highly technical DataFrame operations.

## 🛠️ Technology Stack

- **UI Framework:** Streamlit
- **Agent Orchestration:** LangGraph / Langchain
- **Language Model:** Google Gemini 2.5 Flash (`langchain-google-genai`)
- **Data Computation:** Pandas, NumPy
- **Data Visualization:** Matplotlib, Seaborn

---

## 🚀 Getting Started

### Prerequisites

You need Python 3.11+ installed on your machine and a free [Google Gemini API Key](https://aistudio.google.com/).

### Installation

1. **Clone this repository**
   ```bash
   git clone https://github.com/yourusername/csv-data-analyst-agent.git
   cd csv-data-analyst-agent
   ```

2. **Install the dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Provide your API Key**
   Rename or create a `.env` file in the root directory and add your Google Gemini API key:
   ```env
   GOOGLE_API_KEY="your_actual_google_api_key_here"
   ```

### Run the Application
```bash
streamlit run app.py
```
This will spin up a local Web UI. From there, simple drag and drop a CSV file and start analyzing!

---

## 📸 Demo & Screenshots

> **Note to recruiter/viewer:** I am currently compiling a GIF demonstrating the ReAct loop and dynamic chart generation. 

*(Replace these placeholders with actual screenshots of your UI after running the app)*

1. **Data Preview Panel & Upload**
   *(Insert Image Here: e.g. `![Data Preview](assets/preview.png)`)*

2. **Self-Correcting Code Execution in Terminal**
   *(Insert Image Here: e.g. `![Code Execution](assets/terminal.png)`)*

3. **Inline Generated Matplotlib Charts**
   *(Insert Image Here: e.g. `![Charts](assets/chart.png)`)*

---

## 🏗️ Architecture Design

This agent demonstrates a classic **3-Tier Agentic Architecture**:
1. **The UI Layer (`app.py`)**: Stateless Streamlit interface handling file persistence, session chunking, chart monitoring, and message history parsing.
2. **The Agent Layer (`agent.py`)**: Implements `langgraph.prebuilt.create_react_agent`, effectively abstracting away the complex decision-making processes into a finite-state machine that invokes LLM reasoning dynamically based on tool responses.
3. **The Tool/Execution Layer (`tools.py`)**: 4 deterministic, namespace-isolated python tools (`[get_dataframe_info, run_python_code, save_chart, list_column_values]`). This enables the agent to safely poke at live DataFrames and render charts.

---

<p align="center">
  Built with ❤️ by You!
</p>
