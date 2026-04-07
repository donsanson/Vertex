from tools.yahoo_finance import get_stock_data
from tools.web_search import search_stock_news
from tools.sec_filings import get_sec_filing_summary
from rag.retriever import get_indexer
import json


def researcher_node(state: dict) -> dict:
    ticker = state["ticker"]
    indexer = get_indexer()

    # 1. Live financial data
    financial_data = get_stock_data.invoke({"ticker": ticker})

    # 2. Recent news
    news = search_stock_news.invoke(
        {"query": f"{ticker} stock news earnings analyst 2024 2025"}
    )

    # 3. SEC filing
    sec_text = get_sec_filing_summary.invoke({"ticker": ticker})

    # 4. Index SEC text + retrieve context
    indexer.index(
        [
            {"content": sec_text, "ticker": ticker, "source": "SEC 10-K"},
            {"content": news, "ticker": ticker, "source": "Web News"},
        ]
    )
    rag_context = indexer.retrieve(
        f"{ticker} revenue growth risks competitive advantages"
    )

    raw_data = {
        "financial": financial_data,
        "news": news,
        "sec_filing": sec_text[:1500],
        "rag_context": rag_context,
    }

    return {**state, "raw_data": raw_data, "step": "researcher_done"}
