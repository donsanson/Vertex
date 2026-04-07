import streamlit as st
from dotenv import load_dotenv

load_dotenv()

from graph.pipeline import run_vertex

st.set_page_config(page_title="VERTEX", page_icon="📈", layout="wide")

st.title("📈 VERTEX")
st.caption("Autonomous Stock Research Agent — powered by a 4-agent LangGraph pipeline")

with st.sidebar:
    st.header("About")
    st.markdown("""
    **VERTEX** runs a 4-agent pipeline:
    1. 🧠 Planner — breaks down research
    2. 🔍 Researcher — fetches live data
    3. 📊 Analyst — writes investment brief
    4. 🔴 Critic — stress-tests the thesis
    """)
    st.markdown("Built with LangGraph + Groq + RAG + MCP")

ticker_input = (
    st.text_input(
        "Enter a stock ticker", placeholder="e.g. NVDA, AAPL, TSLA", max_chars=10
    )
    .upper()
    .strip()
)

if st.button("🚀 Run VERTEX Analysis", type="primary") and ticker_input:
    st.divider()

    # Live step tracker
    step_col1, step_col2, step_col3, step_col4 = st.columns(4)
    with step_col1:
        p1 = st.empty()
    with step_col2:
        p2 = st.empty()
    with step_col3:
        p3 = st.empty()
    with step_col4:
        p4 = st.empty()

    p1.info("🧠 Planner running...")
    p2.empty()
    p3.empty()
    p4.empty()

    with st.spinner(f"Researching {ticker_input}... this takes ~30 seconds"):
        try:
            # Run full pipeline
            p1.success("✅ Planner done")
            p2.info("🔍 Researcher running...")
            result = run_vertex(ticker_input)
            p2.success("✅ Researcher done")
            p3.success("✅ Analyst done")
            p4.success("✅ Critic done")
        except Exception as e:
            st.error(f"Analysis failed: {e}")
            st.stop()

    brief = result.get("analyst_brief", {})
    critique = result.get("critique", {})
    raw = result.get("raw_data", {})

    st.divider()

    # Verdict banner
    final_rec = critique.get(
        "final_recommendation", brief.get("initial_recommendation", "N/A")
    )
    final_conf = critique.get("final_confidence", brief.get("confidence_score", 0))

    color_map = {"BUY": "green", "SELL": "red", "HOLD": "orange"}
    rec_word = final_rec.split()[0] if final_rec else "N/A"
    st.markdown(f"## :{color_map.get(rec_word, 'gray')}[{final_rec}]")
    st.caption(critique.get("verdict", ""))
    st.progress(
        int(final_conf) if isinstance(final_conf, (int, float)) else 50,
        text=f"Confidence: {final_conf}%",
    )

    st.divider()

    # Two column layout
    col1, col2 = st.columns(2)

    with col1:
        st.subheader("📊 Analyst brief")
        if "error" not in brief:
            st.markdown(f"**Overview:** {brief.get('company_overview', 'N/A')}")
            st.markdown("**Bull case 🟢**")
            st.info(brief.get("bull_case", "N/A"))
            st.markdown("**Bear case 🔴**")
            st.warning(brief.get("bear_case", "N/A"))
            st.markdown(f"**Key catalyst:** {brief.get('catalyst', 'N/A')}")

            metrics = brief.get("key_metrics", {})
            if metrics:
                st.markdown("**Key metrics**")
                for k, v in metrics.items():
                    st.markdown(f"- **{k}**: {v}")
        else:
            st.error(brief.get("raw", "Parse error"))

    with col2:
        st.subheader("🔴 Critic's challenge")
        if "error" not in critique:
            st.markdown("**Weaknesses found**")
            for w in critique.get("weaknesses", []):
                st.error(f"⚠️ {w}")

            st.markdown("**Missed risks**")
            for r in critique.get("missed_risks", []):
                st.warning(f"🚨 {r}")

            st.markdown(f"**Counter thesis:** {critique.get('counter_thesis', 'N/A')}")
            st.markdown(f"**Data gaps:** {critique.get('data_gaps', 'N/A')}")
        else:
            st.error(critique.get("raw", "Parse error"))

    # Raw data expanders
    with st.expander("📈 Raw financial data"):
        st.json(raw.get("financial", {}))

    with st.expander("📰 News sources used"):
        st.text(raw.get("news", "None"))

    with st.expander("📄 SEC filing excerpt"):
        st.text(raw.get("sec_filing", "None"))

    with st.expander("🗂️ RAG context retrieved"):
        st.text(raw.get("rag_context", "None"))
