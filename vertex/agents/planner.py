from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
import os, json

llm = ChatGroq(
    model="llama-3.3-70b-versatile", api_key=os.getenv("GROQ_API_KEY"), temperature=0
)


def planner_node(state: dict) -> dict:
    ticker = state["ticker"]
    prompt = f"""You are a financial research planner.
Given the stock ticker {ticker}, break down the research into exactly these 4 subtasks:
1. Fetch live price, PE, revenue, and analyst targets from Yahoo Finance
2. Search for recent news, earnings surprises, and analyst upgrades/downgrades
3. Extract key risks and growth drivers from the latest SEC 10-K filing
4. Retrieve relevant context from indexed filings

Respond with a JSON list of subtask strings only. No explanation."""

    response = llm.invoke([HumanMessage(content=prompt)])
    try:
        subtasks = json.loads(response.content)
    except:
        subtasks = [
            f"Fetch financial data for {ticker}",
            f"Search recent news for {ticker}",
            f"Get SEC 10-K for {ticker}",
            f"Retrieve RAG context for {ticker}",
        ]

    return {**state, "subtasks": subtasks, "step": "planner_done"}
