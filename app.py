"""Contract Review & Risk Highlighting Tool - Streamlit UI."""

import json
from datetime import datetime

import streamlit as st

from utils.file_reader import extract_text
from utils.analyzer import analyze_contract

# pages
st.set_page_config(page_title="Contract Review Assistant",
                   page_icon="📄", layout="wide")

st.title("📄 AI Contract Review & Risk Highlighting")
st.caption("Upload a contract (PDF, DOCX or TXT) to get an AI-generated "
           "summary, key clauses, obligations, dates and risk highlights.")

# session in memory
if "contracts_reviewed" not in st.session_state:
    st.session_state.contracts_reviewed = 0
if "total_risks" not in st.session_state:
    st.session_state.total_risks = 0
if "high_risks" not in st.session_state:
    st.session_state.high_risks = 0
if "result" not in st.session_state:
    st.session_state.result = None
if "current_file" not in st.session_state:
    st.session_state.current_file = "unknown"

# sidebar
with st.sidebar:
    st.header("📊 Review Dashboard")
    st.metric("Contracts reviewed", st.session_state.contracts_reviewed)
    st.metric("Total risks found", st.session_state.total_risks)
    st.metric("High risks found", st.session_state.high_risks)
    st.divider()
    st.markdown(
        "**How it works**  \n"
        "1. Upload a contract  \n"
        "2. Text is extracted locally  \n"
        "3. An LLM analyzes it  \n"
        "4. Risks are color-coded below"
    )

# file upload
uploaded_file = st.file_uploader("Upload a contract",
                                 type=["pdf", "docx", "txt"])

if uploaded_file:
    contract_text = extract_text(uploaded_file)

    if not contract_text.strip():
        st.error("Could not extract text. If this is a scanned PDF it needs "
                 "OCR, which this demo does not include.")
    else:
        with st.expander("👀 Preview extracted text"):
            st.text(contract_text[:3000])

        if st.button("🔍 Analyze Contract", type="primary"):
            with st.spinner("Analyzing contract with AI..."):
                try:
                    result = analyze_contract(contract_text)
                    st.session_state.result = result
                    st.session_state.current_file = uploaded_file.name
                    st.session_state.contracts_reviewed += 1
                    risks = result.get("risks", [])
                    st.session_state.total_risks += len(risks)
                    st.session_state.high_risks += sum(
                        1 for r in risks if r.get("risk_level") == "High")
                except Exception as e:
                    st.error(f"Analysis failed: {e}")

# results
result = st.session_state.result
if result:
    st.divider()
    st.subheader("📝 Summary")
    st.info(result.get("summary", "No summary produced."))

    col1, col2 = st.columns(2)
    with col1:
        st.markdown(f"**Contract type:** {result.get('contract_type', 'Unknown')}")
    with col2:
        parties = ", ".join(result.get("parties", [])) or "Not detected"
        st.markdown(f"**Parties:** {parties}")

    tab1, tab2, tab3, tab4 = st.tabs(
        ["🚩 Risks", "📌 Key Clauses", "✅ Obligations", "📅 Key Dates"])

    with tab1:
        risks = result.get("risks", [])
        if not risks:
            st.success("No significant risks detected.")
        for risk in risks:
            level = risk.get("risk_level", "Low")
            text = (f"**[{level} Risk] {risk.get('issue', '')}**\n\n"
                    f"Clause: _{risk.get('clause', '')}_\n\n"
                    f"Recommendation: {risk.get('recommendation', '')}")
            if level == "High":
                st.error(text)
            elif level == "Medium":
                st.warning(text)
            else:
                st.info(text)

    with tab2:
        for clause in result.get("key_clauses", []):
            with st.expander(clause.get("clause_type", "Clause")):
                st.markdown(f"_{clause.get('clause_text', '')}_")
                st.markdown(clause.get("explanation", ""))

    with tab3:
        for ob in result.get("obligations", []):
            st.markdown(f"- {ob}")

    with tab4:
        dates = result.get("key_dates", [])
        if dates:
            st.table(dates)
        else:
            st.write("No key dates detected.")

    # download report
    lines = ["# Contract Review Report",
             f"**File:** {st.session_state.current_file}",
             f"**Type:** {result.get('contract_type', 'Unknown')}",
             "", "## Summary", result.get("summary", ""), "", "## Risks"]
    for r in result.get("risks", []):
        lines.append(f"- **{r.get('risk_level')}**: {r.get('issue')} — "
                     f"{r.get('recommendation')}")
    lines += ["", "## Obligations"]
    for ob in result.get("obligations", []):
        lines.append(f"- {ob}")
    st.download_button("⬇️ Download report (Markdown)", "\n".join(lines),
                       file_name="contract_review_report.md")

    # feedback loop
    st.divider()
    st.subheader("💬 Was this analysis helpful?")

    def save_feedback(value):
        entry = {"time": datetime.now().isoformat(),
                 "file": st.session_state.current_file,
                 "feedback": value}
        try:
            with open("feedback.json", "r") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []
        data.append(entry)
        with open("feedback.json", "w") as f:
            json.dump(data, f, indent=2)

    fcol1, fcol2 = st.columns(2)
    with fcol1:
        if st.button("👍 Helpful"):
            save_feedback("positive")
            st.success("Thanks! Feedback saved.")
    with fcol2:
        if st.button("👎 Not helpful"):
            save_feedback("negative")
            st.success("Feedback saved — used to improve prompts over time.")