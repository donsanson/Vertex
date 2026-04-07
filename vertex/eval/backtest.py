import sys, os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.pipeline import run_vertex
from dotenv import load_dotenv

load_dotenv()

TEST_TICKERS = ["NVDA", "AAPL", "TSLA", "META", "AMZN"]


def run_eval():
    results = []
    for ticker in TEST_TICKERS:
        print(f"\nRunning VERTEX on {ticker}...")
        try:
            result = run_vertex(ticker)
            brief = result.get("analyst_brief", {})
            critique = result.get("critique", {})
            results.append(
                {
                    "ticker": ticker,
                    "analyst_rec": brief.get("initial_recommendation", "N/A"),
                    "critic_rec": critique.get("final_recommendation", "N/A"),
                    "confidence": critique.get("final_confidence", "N/A"),
                    "verdict": critique.get("verdict", "N/A")[:80],
                }
            )
        except Exception as e:
            results.append({"ticker": ticker, "error": str(e)})

    print("\n\n===== VERTEX EVAL RESULTS =====")
    print(f"{'Ticker':<8} {'Analyst':<10} {'Critic':<10} {'Conf':>6}  Verdict")
    print("-" * 70)
    for r in results:
        if "error" in r:
            print(f"{r['ticker']:<8} ERROR: {r['error'][:50]}")
        else:
            print(
                f"{r['ticker']:<8} {r['analyst_rec']:<10} {r['critic_rec']:<10} {str(r['confidence']):>6}%  {r['verdict']}"
            )


if __name__ == "__main__":
    run_eval()
