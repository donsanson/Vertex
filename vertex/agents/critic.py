from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
import os, json

llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    api_key=os.getenv("GROQ_API_KEY"),
    temperature=0.4,  # Slightly higher temp for creative critique
)


def critic_node(state: dict) -> dict:
    ticker = state["ticker"]
    brief = state["analyst_brief"]
    data = state["raw_data"]

    prompt = f"""You are a skeptical hedge fund analyst reviewing this investment brief for {ticker}.
Your job is to find holes, challenge assumptions, and stress-test the thesis.

ANALYST BRIEF:
{json.dumps(brief, indent=2)}

ORIGINAL DATA:
{json.dumps(data["financial"], indent=2)}

Critique this brief aggressively and produce a JSON response with these keys:
{{
  "weaknesses": ["list of 3 specific weaknesses in the analyst's argument"],
  "missed_risks": ["list of 2 risks the analyst ignored"],
  "counter_thesis": "the strongest argument AGAINST the analyst's recommendation",
  "data_gaps": "what information is missing that would change this analysis",
  "final_recommendation": "BUY / HOLD / SELL after considering the critique",
  "final_confidence": number between 0 and 100,
  "verdict": "one sentence final verdict"
}}

Be specific. Reference actual numbers from the data. Respond with JSON only."""

    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        content = response.content.replace("```json", "").replace("```", "").strip()
        critique = json.loads(content)
    except:
        critique = {"error": "Critique parse failed", "raw": response.content}

    return {**state, "critique": critique, "step": "critic_done"}
