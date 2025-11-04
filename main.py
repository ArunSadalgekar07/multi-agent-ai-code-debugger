import streamlit as st
import ollama
import tempfile
import subprocess
import sys
import os
import json
from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

# ============================================
# 🧱 Database setup
# ============================================
Base = declarative_base()

class DebugSession(Base):
    __tablename__ = "debug_sessions"
    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    input_code = Column(Text)
    fixed_code = Column(Text)
    error_log = Column(Text)
    output = Column(Text)
    analysis = Column(Text)

engine = create_engine("sqlite:///debug_sessions.db")
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)
db = Session()

# ============================================
# 🧠 Ollama Client
# ============================================
MODEL = "llama3"

class OllamaClient:
    def __init__(self, model=MODEL):
        self.model = model

    def chat(self, messages):
        """Wrapper around Ollama chat."""
        try:
            response = ollama.chat(model=self.model, messages=messages)
            return response["message"]["content"]
        except Exception as e:
            return f"Error from Ollama: {e}"

llm = OllamaClient(MODEL)

# ============================================
# 🧩 Helper: Run user code
# ============================================
def run_code(code):
    """Run user Python code and capture stdout/stderr."""
    with tempfile.NamedTemporaryFile(delete=False, suffix=".py", mode="w") as tmp:
        tmp.write(code)
        tmp_path = tmp.name
    try:
        result = subprocess.run(
            [sys.executable, tmp_path],
            capture_output=True,
            text=True,
            timeout=10
        )
        return result.stdout.strip(), result.stderr.strip()
    except subprocess.TimeoutExpired:
        return "", "⏱️ Code execution timed out!"
    finally:
        try:
            os.remove(tmp_path)
        except:
            pass

# ============================================
# 🤖 AI Agents
# ============================================

def parser_agent(code):
    """Analyzes and finds syntax or logical issues."""
    prompt = f"""
You are a **Python Parser Agent**.
Analyze the given code and describe:
1. What the code is trying to do
2. Any syntax or runtime errors
3. Suggestions for what might be wrong

Return your response in plain text.

Code:
{code}
"""
    return llm.chat([
        {"role": "system", "content": "You are a professional Python code parser and static analyzer."},
        {"role": "user", "content": prompt}
    ])

def fixer_agent(code, parser_feedback):
    """Fixes issues found by the parser."""
    prompt = f"""
You are a **Python Fixer Agent**.
Fix the given code based on the parser feedback.
Return only corrected code — no explanations.

Parser Feedback:
{parser_feedback}

Original Code:
{code}
"""
    return llm.chat([
        {"role": "system", "content": "You are an expert Python code fixer."},
        {"role": "user", "content": prompt}
    ])

def analyze_code_quality(fixed_code):
    """Analyzes the quality of the fixed code."""
    prompt = f"""
You are a **Python Code Quality Analyzer Agent**.
Analyze the code for:
- Code readability
- Efficiency
- Error handling
- Best practices

Then provide a 5-line summary with an overall rating (1–10).

Code:
{fixed_code}
"""
    return llm.chat([
        {"role": "system", "content": "You are an expert Python code reviewer."},
        {"role": "user", "content": prompt}
    ])

# ============================================
# 🎨 Streamlit UI
# ============================================
st.set_page_config(page_title="AI Code Debugger (Multi-Agent Offline)", layout="wide")
st.title("🤖 Multi-Agent AI Code Debugger")
st.caption("Runs locally via Ollama — No API keys or internet required 🚀")

code_input = st.text_area("🧑‍💻 Paste your Python code here:", height=250, placeholder="print('Hello Wrold')")

if st.button("🚀 Debug & Analyze", use_container_width=True):
    if not code_input.strip():
        st.warning("Please enter some Python code first!")
        st.stop()

    # Step 1️⃣ — Run the code first
    st.subheader("🧩 Step 1: Running Original Code")
    stdout, stderr = run_code(code_input)
    st.code(stdout + ("\n\n" + stderr if stderr else ""), language="text")

    # Step 2️⃣ — Parser Agent
    with st.spinner("🔍 Parser Agent analyzing your code..."):
        parser_feedback = parser_agent(code_input)
    st.subheader("🧠 Step 2: Parser Agent Feedback")
    st.markdown(parser_feedback)

    # Step 3️⃣ — Fixer Agent
    with st.spinner("🧩 Fixer Agent rewriting your code..."):
        fixed_code = fixer_agent(code_input, parser_feedback)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("#### 🧾 Original Code")
        st.code(code_input, language="python")
    with col2:
        st.markdown("#### 🔧 Fixed Code (by LLaMA-3)")
        st.code(fixed_code, language="python")

    # Step 4️⃣ — Run the fixed code
    st.subheader("🧪 Step 4: Testing Fixed Code")
    out, err = run_code(fixed_code)
    st.code(out + ("\n\n" + err if err else ""), language="text")

    # Step 5️⃣ — Code Quality Analysis
    with st.spinner("📊 Analyzing code quality..."):
        analysis = analyze_code_quality(fixed_code)
    st.subheader("📊 Step 5: Code Quality Review")
    st.markdown(analysis)

    # Step 6️⃣ — Save to DB
    session = DebugSession(
        input_code=code_input,
        fixed_code=fixed_code,
        error_log=stderr,
        output=out + err,
        analysis=analysis
    )
    db.add(session)
    db.commit()

# ============================================
# 📜 Sidebar: History
# ============================================
st.sidebar.header("📜 Debug History")
if st.sidebar.button("🔄 Refresh History"):
    st.rerun()

for s in db.query(DebugSession).order_by(DebugSession.timestamp.desc()).limit(5):
    with st.sidebar.expander(f"🕒 {s.timestamp.strftime('%Y-%m-%d %H:%M:%S')}"):
        st.sidebar.markdown("**Original Code:**")
        st.sidebar.code(s.input_code[:150] + "..." if len(s.input_code) > 150 else s.input_code)
        st.sidebar.markdown("**Fixed Code:**")
        st.sidebar.code(s.fixed_code[:150] + "..." if len(s.fixed_code) > 150 else s.fixed_code)
        st.sidebar.markdown("**Quality Analysis:**")
        st.sidebar.write(s.analysis[:200] + "..." if len(s.analysis) > 200 else s.analysis)
