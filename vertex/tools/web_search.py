from tavily import TavilyClient
from langchain_core.tools import tool
from dotenv import load_dotenv
import os

load_dotenv()


@tool
def search_stock_news(query: str) -> str:
    """Search for recent news, analyst opinions, and market sentiment about a stock."""
    try:
        client = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))
        results = client.search(
            query=query, search_depth="advanced", max_results=5, include_answer=True
        )
        output = f"Summary: {results.get('answer', 'No summary')}\n\nSources:\n"
        for r in results.get("results", []):
            output += f"- {r['title']}: {r['content'][:200]}\n"
        return output
    except Exception as e:
        return f"Search failed: {str(e)}"
