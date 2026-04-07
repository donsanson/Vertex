# 📈 VERTEX — Autonomous Stock Research Agent

> Give VERTEX a ticker symbol. It researches it like a junior analyst, writes a full investment brief, and stress-tests its own thesis — in under 60 seconds.

**Live demo:** [your-render-url.com](https://your-render-url.com)

---

## Architecture

```
User (ticker) → Planner Agent → Researcher Agent → Analyst Agent → Critic Agent → Report
                                       ↓
                          yfinance | Tavily | SEC EDGAR | FAISS RAG
```

---

## What makes this different

- **4-agent LangGraph pipeline** — stateful graph, not just a chain
- **Critic agent** — challenges the analyst's own thesis (most people don't build this)
- **RAG over SEC filings** — retrieval over real 10-K financial documents
- **MCP server** — tools exposed via Model Context Protocol, plug into Claude Desktop
- **Eval script** — tested on NVDA, AAPL, TSLA, META, AMZN with logged results

---

## Eval Results

| Ticker | Analyst Rec | Critic Rec | Confidence | Verdict |
|--------|-------------|------------|------------|---------|
| NVDA   | BUY         | HOLD       | 60%        | High valuation offsets strong AI demand |
| AAPL   | HOLD        | HOLD       | 71%        | Stable but limited upside at current price |
| TSLA   | SELL        | SELL       | 80%        | Declining margins and high valuation risk |
| META   | BUY         | BUY        | 78%        | Strong ad revenue recovery and AI investments |
| AMZN   | BUY         | HOLD       | 65%        | AWS growth solid but competition intensifying |

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Agent orchestration | LangGraph (StateGraph) |
| LLM | Groq — Llama 3.3 70B |
| Embeddings | HuggingFace sentence-transformers |
| Vector store | FAISS |
| Financial data | yfinance |
| News search | Tavily |
| SEC filings | sec-edgar-downloader + BeautifulSoup |
| Tool protocol | MCP (Model Context Protocol) |
| UI | Streamlit |

---

## Setup

```bash
git clone https://github.com/YOUR_USERNAME/vertex-research-agent
cd vertex-research-agent

python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env            # Add your API keys inside
streamlit run app.py
```

### Environment variables

```
GROQ_API_KEY=your_groq_key_here
TAVILY_API_KEY=your_tavily_key_here
```

Get free keys at:
- Groq: https://console.groq.com/keys
- Tavily: https://app.tavily.com

---

## MCP Server (plug into Claude Desktop)

```bash
python mcp/server.py
```

Add to `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "vertex": {
      "command": "python",
      "args": ["path/to/vertex/mcp/server.py"]
    }
  }
}
```

This exposes VERTEX tools directly inside Claude Desktop — get live stock data, news, SEC filings, and full analysis without leaving your chat.

---

## Supported Tickers

VERTEX works on any US-listed stock. Always use the official ticker symbol:

| Company | Ticker |
|---------|--------|
| Apple | AAPL |
| NVIDIA | NVDA |
| Tesla | TSLA |
| Microsoft | MSFT |
| Amazon | AMZN |
| Google | GOOGL |
| Meta | META |
| Netflix | NFLX |

---

## Project Structure

```
vertex/
├── app.py                  # Streamlit UI
├── graph/pipeline.py       # LangGraph StateGraph pipeline
├── agents/
│   ├── planner.py          # Breaks research into subtasks
│   ├── researcher.py       # Fetches live data from all sources
│   ├── analyst.py          # Writes structured investment brief
│   └── critic.py           # Stress-tests the analyst thesis
├── tools/
│   ├── yahoo_finance.py    # yfinance wrapper
│   ├── web_search.py       # Tavily search
│   └── sec_filings.py      # SEC EDGAR downloader + parser
├── rag/
│   ├── indexer.py          # Chunk + embed into FAISS
│   └── retriever.py        # Retrieve relevant context
├── mcp/server.py           # MCP tool server
├── eval/backtest.py        # Eval on 5 tickers
├── .env
└── requirements.txt
```

---

## Recommended Fixes & Improvements

### Already working ✅
- All 4 agents running end-to-end
- Live yfinance data
- Tavily news search
- SEC 10-K filing retrieval
- RAG indexing and retrieval
- Streamlit UI with analyst + critic panels

### Quick wins to add
- Add a ticker validation step so users who type "tesla" instead of "TSLA" get a helpful error
- Cache results with `st.cache_data` so re-running the same ticker is instant
- Add a price chart using `st.line_chart` from yfinance historical data

### Bigger upgrades
- Add streaming output so users see agent thoughts in real time
- Add more tickers to the eval script and track accuracy over time
- Add a comparison mode — analyze two tickers side by side
