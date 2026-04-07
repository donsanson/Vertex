import os
from pathlib import Path
from sec_edgar_downloader import Downloader
from bs4 import BeautifulSoup
from langchain_core.tools import tool


@tool
def get_sec_filing_summary(ticker: str) -> str:
    """Download and extract key text from the latest 10-K SEC filing for a ticker."""
    try:
        dl = Downloader("VERTEX Research", "vertex@research.com", "sec_data")
        dl.get("10-K", ticker, limit=1)

        base = Path("sec_data") / "sec-edgar-filings" / ticker.upper() / "10-K"
        if not base.exists():
            return f"No 10-K found for {ticker}"

        filing_dir = sorted(base.iterdir())[-1]

        # Search all file types
        all_files = (
            list(filing_dir.rglob("*.htm"))
            + list(filing_dir.rglob("*.html"))
            + list(filing_dir.rglob("*.txt"))
        )

        if not all_files:
            return f"No filing files found in {filing_dir}"

        # Pick the largest file (most likely the actual filing)
        target = max(all_files, key=lambda f: f.stat().st_size)

        with open(target, "r", encoding="utf-8", errors="ignore") as f:
            soup = BeautifulSoup(f.read(), "html.parser")

        text = soup.get_text(separator=" ", strip=True)
        return f"SEC 10-K for {ticker.upper()}:\n{text[:3000]}"
    except Exception as e:
        return f"SEC filing error: {str(e)}"
