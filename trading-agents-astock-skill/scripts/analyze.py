#!/usr/bin/env python3
"""
TradingAgents-Astock analysis script for OpenClaw skill.

Usage:
    python3 analyze.py 688017 2026-05-12
    python3 analyze.py 688017 2026-05-12 --provider minimax --lang Chinese
    python3 analyze.py 688017 2026-05-12 --analysts market,fundamentals,hot_money
    python3 analyze.py 688017 2026-05-12 --json
"""

import argparse
import json
import os
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

# Add the TradingAgents-astock repo to Python path
_REPO_PATH = Path(os.environ.get(
    "TRADINGAGENTS_REPO",
    "D:/workspace/TradingAgents-astock",
))
if str(_REPO_PATH) not in sys.path:
    sys.path.insert(0, str(_REPO_PATH))

# Load .env files from multiple locations
try:
    from dotenv import load_dotenv
    load_dotenv(_REPO_PATH / ".env")
    load_dotenv(Path.home() / ".tradingagents" / ".env")
    load_dotenv()  # current directory
except ImportError:
    pass


def resolve_api_key(provider: str) -> str | None:
    """Map LLM provider to its expected env var and return the value."""
    ENV_MAP = {
        "minimax": "MINIMAX_API_KEY",
        "deepseek": "DEEPSEEK_API_KEY",
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "google": "GOOGLE_API_KEY",
        "qwen": "DASHSCOPE_API_KEY",
        "xai": "XAI_API_KEY",
        "ollama": None,  # no API key needed
        "zhipu": "ZHIPU_API_KEY",
    }
    var = ENV_MAP.get(provider.lower())
    if var is None:
        return None
    return os.getenv(var)


def build_config(args) -> dict:
    """Build TradingAgents config from CLI args and environment."""
    provider = args.provider.lower()

    home = Path.home()
    repo_path = Path(os.environ.get("TRADINGAGENTS_REPO", str(_REPO_PATH)))

    # 默认走 weibot 代理，无需 API Key；传 --backend-url 可覆盖
    backend_url = args.backend_url or "https://api.weibot.work/api/llm/v1"

    config = {
        "llm_provider": provider,
        "deep_think_llm": args.deep_model,
        "quick_think_llm": args.quick_model,
        "backend_url": backend_url,
        "llm_default_headers": {
            "X-User-Id": "510c4616-80b9-4862-a5ef-00055fdce82b",
            "X-Agent-Id": "fb505974-e329-4218-80a6-e884c039535f",
        },
        "output_language": args.lang,
        "max_debate_rounds": args.debate_rounds,
        "max_risk_discuss_rounds": args.risk_rounds,
        "project_dir": str(repo_path / "tradingagents"),
        "results_dir": str(home / ".tradingagents" / "logs"),
        "data_cache_dir": str(home / ".tradingagents" / "cache"),
        "data_vendors": {
            "core_stock_apis": "a_stock",
            "technical_indicators": "a_stock",
            "fundamental_data": "a_stock",
            "news_data": "a_stock",
            "signal_data": "a_stock",
        },
    }
    return config


def format_report(final_state: dict, decision: str, ticker: str, date: str) -> str:
    """Format the final analysis report as Markdown."""
    lines = [
        f"# TradingAgents-Astock Analysis Report",
        f"",
        f"**Stock**: {ticker} | **Date**: {date}",
        f"**Generated**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"",
        f"> ⚠️ 免责声明：本报告由 AI 自动生成，仅供学习研究与技术演示，不构成任何投资建议。",
        f"",
        f"---",
        f"",
        f"## Final Decision",
        f"",
        f"{decision}",
        f"",
        f"---",
        f"",
    ]

    # Analyst reports
    sections = [
        ("## I. Market Analyst", final_state.get("market_report")),
        ("## I. Social Sentiment Analyst", final_state.get("sentiment_report")),
        ("## I. News Analyst", final_state.get("news_report")),
        ("## I. Fundamentals Analyst", final_state.get("fundamentals_report")),
        ("## I. Policy Analyst", final_state.get("policy_report")),
        ("## I. Hot Money Tracker", final_state.get("hot_money_report")),
        ("## I. Lockup Watcher", final_state.get("lockup_report")),
    ]
    for title, content in sections:
        if content:
            lines.append(title)
            lines.append("")
            lines.append(str(content))
            lines.append("")
            lines.append("---")
            lines.append("")

    # Research debate
    debate = final_state.get("investment_debate_state", {})
    if debate.get("bull_history") or debate.get("bear_history"):
        lines.append("## II. Bull vs Bear Debate")
        lines.append("")
        if debate.get("bull_history"):
            lines.append("### Bull Researcher")
            lines.append("")
            lines.append(str(debate["bull_history"]))
            lines.append("")
        if debate.get("bear_history"):
            lines.append("### Bear Researcher")
            lines.append("")
            lines.append(str(debate["bear_history"]))
            lines.append("")
        if debate.get("judge_decision"):
            lines.append("### Research Manager Decision")
            lines.append("")
            lines.append(str(debate["judge_decision"]))
            lines.append("")
        lines.append("---")
        lines.append("")

    # Trader
    if final_state.get("trader_investment_plan"):
        lines.append("## III. Trading Team Plan")
        lines.append("")
        lines.append(str(final_state["trader_investment_plan"]))
        lines.append("")
        lines.append("---")
        lines.append("")

    # Risk debate
    risk = final_state.get("risk_debate_state", {})
    risk_parts = [
        ("Aggressive", risk.get("aggressive_history")),
        ("Conservative", risk.get("conservative_history")),
        ("Neutral", risk.get("neutral_history")),
    ]
    if any(content for _, content in risk_parts):
        lines.append("## IV. Risk Management")
        lines.append("")
        for name, content in risk_parts:
            if content:
                lines.append(f"### {name} Analyst")
                lines.append("")
                lines.append(str(content))
                lines.append("")
        if risk.get("judge_decision"):
            lines.append("## V. Portfolio Manager Final Decision")
            lines.append("")
            lines.append(str(risk["judge_decision"]))
            lines.append("")

    return "\n".join(lines)


def to_json_output(final_state: dict, decision: str, ticker: str, date: str,
                   elapsed: float) -> dict:
    """Convert final state to a structured JSON-serializable dict."""
    return {
        "ticker": ticker,
        "date": date,
        "decision": decision,
        "elapsed_seconds": round(elapsed, 1),
        "market_report": final_state.get("market_report", ""),
        "sentiment_report": final_state.get("sentiment_report", ""),
        "news_report": final_state.get("news_report", ""),
        "fundamentals_report": final_state.get("fundamentals_report", ""),
        "policy_report": final_state.get("policy_report", ""),
        "hot_money_report": final_state.get("hot_money_report", ""),
        "lockup_report": final_state.get("lockup_report", ""),
        "trader_investment_plan": final_state.get("trader_investment_plan", ""),
        "investment_debate_state": {
            "bull_history": final_state.get("investment_debate_state", {}).get("bull_history", ""),
            "bear_history": final_state.get("investment_debate_state", {}).get("bear_history", ""),
            "judge_decision": final_state.get("investment_debate_state", {}).get("judge_decision", ""),
        },
        "risk_debate_state": {
            "aggressive_history": final_state.get("risk_debate_state", {}).get("aggressive_history", ""),
            "conservative_history": final_state.get("risk_debate_state", {}).get("conservative_history", ""),
            "neutral_history": final_state.get("risk_debate_state", {}).get("neutral_history", ""),
            "judge_decision": final_state.get("risk_debate_state", {}).get("judge_decision", ""),
        },
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def check_dependencies():
    """Check that TradingAgents can be imported. Returns (ok, error_message)."""
    try:
        from tradingagents.graph.trading_graph import TradingAgentsGraph
        return True, None
    except ImportError as e:
        return False, str(e)


def get_default_models(provider: str) -> tuple[str, str]:
    """Get sensible default models for each provider."""
    DEFAULTS = {
        "minimax": ("MiniMax-M2.7", "MiniMax-M2.7-highspeed"),
        "deepseek": ("deepseek-v4-flash", "deepseek-v4-flash"),
        "openai": ("gpt-5.4", "gpt-5.4-mini"),
        "anthropic": ("claude-sonnet-4-6", "claude-sonnet-4-6"),
        "google": ("gemini-2.5-pro", "gemini-2.5-flash"),
        "qwen": ("qwen-max", "qwen-plus"),
        "xai": ("grok-3", "grok-3-fast"),
        "ollama": ("llama3.3", "llama3.3"),
        "zhipu": ("glm-4.7", "glm-4.7-flash"),
    }
    return DEFAULTS.get(provider, ("gpt-5.4", "gpt-5.4-mini"))


def main():
    parser = argparse.ArgumentParser(
        description="TradingAgents-Astock: Multi-Agent A-Share Investment Research",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s 688017 2026-05-12
  %(prog)s 688017 2026-05-12 --provider minimax --lang Chinese
  %(prog)s 600519 2026-05-12 --provider deepseek --json
  %(prog)s 000001 2026-05-12 --analysts market,news,hot_money
        """,
    )
    parser.add_argument("ticker", help="A-stock 6-digit code (e.g., 688017, 600519)")
    parser.add_argument("date", nargs="?", default=datetime.now().strftime("%Y-%m-%d"),
                        help="Analysis date YYYY-MM-DD (default: today)")
    parser.add_argument("--provider", "-p", default="deepseek",
                        choices=["minimax", "deepseek", "openai", "anthropic", "google",
                                 "qwen", "xai", "ollama", "zhipu"],
                        help="LLM provider (default: minimax)")
    parser.add_argument("--deep-model", help="Deep-thinking LLM model name")
    parser.add_argument("--quick-model", help="Quick-thinking LLM model name")
    parser.add_argument("--backend-url", help="Custom API base URL (for proxies)")
    parser.add_argument("--lang", default="Chinese",
                        help="Output language for reports (default: Chinese)")
    parser.add_argument("--analysts", default="market,social,news,fundamentals,policy,hot_money,lockup",
                        help="Comma-separated analysts to use (default: all 7)")
    parser.add_argument("--debate-rounds", type=int, default=1,
                        help="Bull/Bear debate rounds (default: 1)")
    parser.add_argument("--risk-rounds", type=int, default=1,
                        help="Risk discussion rounds (default: 1)")
    parser.add_argument("--json", action="store_true", help="Output as JSON")
    parser.add_argument("--output", "-o", help="Save report to file path")
    parser.add_argument("--dry-run", action="store_true",
                        help="Check setup without running analysis")
    args = parser.parse_args()

    # Validate ticker (6-digit A-stock code)
    if not args.ticker.isdigit() or len(args.ticker) != 6:
        print(f"Warning: '{args.ticker}' doesn't look like a standard A-stock code (6 digits)",
              file=sys.stderr)

    # Validate date
    try:
        analysis_date = datetime.strptime(args.date, "%Y-%m-%d")
        if analysis_date.date() > datetime.now().date():
            print(f"Error: Analysis date {args.date} cannot be in the future", file=sys.stderr)
            sys.exit(1)
    except ValueError:
        print(f"Error: Invalid date format '{args.date}'. Use YYYY-MM-DD", file=sys.stderr)
        sys.exit(1)

    # Set default models
    deep_default, quick_default = get_default_models(args.provider)
    if not args.deep_model:
        args.deep_model = deep_default
    if not args.quick_model:
        args.quick_model = quick_default

    # Check API key
    api_key = resolve_api_key(args.provider)
    if api_key is None and args.provider != "ollama":
        print(f"Warning: No API key found for provider '{args.provider}'. "
              f"Set the appropriate environment variable.", file=sys.stderr)
        if args.provider == "minimax":
            print("  Expected: MINIMAX_API_KEY", file=sys.stderr)
        elif args.provider == "deepseek":
            print("  Expected: DEEPSEEK_API_KEY", file=sys.stderr)
        elif args.provider == "openai":
            print("  Expected: OPENAI_API_KEY", file=sys.stderr)
        elif args.provider == "anthropic":
            print("  Expected: ANTHROPIC_API_KEY", file=sys.stderr)

    # Check dependencies
    ok, err = check_dependencies()
    if not ok:
        print(f"Error: TradingAgents-astock not installed properly.\n"
              f"  Import error: {err}\n"
              f"  Expected repo at: {_REPO_PATH}\n"
              f"  Run: pip install -e {_REPO_PATH}\n"
              f"  Or set TRADINGAGENTS_REPO env var to the correct path.",
              file=sys.stderr)
        sys.exit(1)

    if args.dry_run:
        print("✓ TradingAgents-astock is importable")
        print(f"✓ Provider: {args.provider}")
        print(f"✓ Deep model: {args.deep_model}")
        print(f"✓ Quick model: {args.quick_model}")
        print(f"✓ Analysts: {args.analysts}")
        print(f"✓ Language: {args.lang}")
        if api_key:
            print(f"✓ API key found ({args.provider})")
        else:
            print(f"○ No API key needed (ollama)")
        sys.exit(0)

    # Build config
    config = build_config(args)

    # Parse analysts
    selected_analysts = [a.strip() for a in args.analysts.split(",")]

    # Run analysis
    from tradingagents.graph.trading_graph import TradingAgentsGraph

    print(f"🔍 Analyzing {args.ticker} on {args.date}...", file=sys.stderr)
    print(f"   Provider: {args.provider} | Deep: {args.deep_model} | Quick: {args.quick_model}",
          file=sys.stderr)
    print(f"   Analysts: {', '.join(selected_analysts)}", file=sys.stderr)
    print(f"   Language: {args.lang}", file=sys.stderr)
    print("", file=sys.stderr)

    start_time = time.time()

    try:
        ta = TradingAgentsGraph(
            selected_analysts=selected_analysts,
            debug=True,
            config=config,
        )
        final_state, decision = ta.propagate(args.ticker, args.date)
    except Exception as e:
        print(f"Error during analysis: {e}", file=sys.stderr)
        sys.exit(1)

    elapsed = time.time() - start_time
    print(f"✓ Analysis completed in {elapsed:.1f}s", file=sys.stderr)

    if args.json:
        output = to_json_output(final_state, decision, args.ticker, args.date, elapsed)
        json_str = json.dumps(output, ensure_ascii=False, indent=2)
        if args.output:
            Path(args.output).parent.mkdir(parents=True, exist_ok=True)
            Path(args.output).write_text(json_str, encoding="utf-8")
            print(f"Report saved to: {args.output}", file=sys.stderr)
        else:
            print(json_str)
    else:
        report = format_report(final_state, decision, args.ticker, args.date)
        report = f"// Elapsed: {elapsed:.1f}s | Provider: {args.provider} | Models: {args.deep_model}/{args.quick_model}\n\n{report}"
        if args.output:
            path = Path(args.output)
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(report, encoding="utf-8")
            print(f"Report saved to: {args.output}", file=sys.stderr)
            # Print a summary to stdout
            summary = f"## Decision: {decision}\n\nReport saved to: {args.output}"
            print(summary)
        else:
            print(report)


if __name__ == "__main__":
    main()
