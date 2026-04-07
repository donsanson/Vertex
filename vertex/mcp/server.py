from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent
import asyncio
import json
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.yahoo_finance import get_stock_data
from tools.web_search import search_stock_news
from tools.sec_filings import get_sec_filing_summary
from graph.pipeline import run_vertex
from dotenv import load_dotenv

load_dotenv()

app = Server("vertex-research")


@app.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="get_stock_data",
            description="Fetch live stock price, PE, revenue and key metrics for a ticker",
            inputSchema={
                "type": "object",
                "properties": {"ticker": {"type": "string"}},
                "required": ["ticker"],
            },
        ),
        Tool(
            name="search_stock_news",
            description="Search recent news and analyst reports for a stock",
            inputSchema={
                "type": "object",
                "properties": {"query": {"type": "string"}},
                "required": ["query"],
            },
        ),
        Tool(
            name="get_sec_filing",
            description="Fetch and parse the latest SEC 10-K filing for a company",
            inputSchema={
                "type": "object",
                "properties": {"ticker": {"type": "string"}},
                "required": ["ticker"],
            },
        ),
        Tool(
            name="run_full_analysis",
            description="Run the complete VERTEX 4-agent pipeline for a ticker",
            inputSchema={
                "type": "object",
                "properties": {"ticker": {"type": "string"}},
                "required": ["ticker"],
            },
        ),
    ]


@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "get_stock_data":
        result = get_stock_data.invoke(arguments)
        return [TextContent(type="text", text=json.dumps(result, indent=2))]
    elif name == "search_stock_news":
        result = search_stock_news.invoke(arguments)
        return [TextContent(type="text", text=result)]
    elif name == "get_sec_filing":
        result = get_sec_filing_summary.invoke(arguments)
        return [TextContent(type="text", text=result)]
    elif name == "run_full_analysis":
        result = run_vertex(arguments["ticker"])
        return [
            TextContent(
                type="text",
                text=json.dumps(
                    {
                        "analyst_brief": result.get("analyst_brief"),
                        "critique": result.get("critique"),
                    },
                    indent=2,
                ),
            )
        ]
    return [TextContent(type="text", text="Unknown tool")]


async def main():
    async with stdio_server() as (read, write):
        await app.run(read, write, app.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
