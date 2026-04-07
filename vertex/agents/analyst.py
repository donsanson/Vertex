from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
import os, json

llm = ChatGroq(
    model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"), temperature=0.2
)


def analyst_node(state: dict) -> dict:
    ticker = state["ticker"]
    data = state["raw_data"]

    prompt = f"""You are a senior equity research analyst. Write a structured investment brief for {ticker}.

FINANCIAL DATA:
{json.dumps(data["financial"], indent=2)}

RECENT NEWS:
{data["news"][:1000]}

SEC FILING EXCERPT:
{data["sec_filing"][:1000]}

RAG CONTEXT (from indexed filings):
{data["rag_context"][:1000]}

Write a JSON investment brief with these exact keys:
{{
  "company_overview": "2-3 sentence company summary",
  "bull_case": "3 strongest reasons to buy",
  "bear_case": "3 strongest reasons to avoid",
  "key_metrics": {{
    "pe_ratio": "value + interpretation",
    "revenue_growth": "value + interpretation",
    "profit_margin": "value + interpretation"
  }},
  "catalyst": "the single biggest upcoming catalyst",
  "initial_recommendation": "BUY / HOLD / SELL with one line reason",
  "confidence_score": number between 0 and 100
}}

Respond with JSON only."""

    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        # Strip markdown fences if present
        content = response.content.replace("```json", "").replace("```", "").strip()
        brief = json.loads(content)
    except:
        brief = {"error": "Failed to parse analyst brief", "raw": response.content}

    return {**state, "analyst_brief": brief, "step": "analyst_done"}
