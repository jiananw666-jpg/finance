# Troubleshooting & Installation Guide

## Requirements

- Python >= 3.10
- Git
- Network access to PyPI (or equivalent mirror)
- At least one LLM API key

## Installation

### 1. Clone the repo

```bash
git clone https://github.com/simonlin1212/TradingAgents-astock.git D:/workspace/TradingAgents-astock
```

### 2. Install dependencies

```bash
cd D:/workspace/TradingAgents-astock
pip install -e .
```

If `pip install -e .` fails due to build isolation issues:

```bash
pip install --no-build-isolation -e .
```

If you need Google Gemini support:

```bash
pip install -e ".[google]"
```

### 3. Configure API keys

Create `D:/workspace/TradingAgents-astock/.env`:

```bash
# At least one of:
MINIMAX_API_KEY=sk-xxx
DEEPSEEK_API_KEY=sk-xxx
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx
```

Or create `~/.tradingagents/.env` for a global config.

### 4. Verify

```bash
python3 scripts/analyze.py 688017 --dry-run
```

Should output:
```
✓ TradingAgents-astock is importable
✓ Provider: minimax
...
```

## Common Issues

### `pip install` fails with proxy error

Set environment variables to bypass proxy:

```bash
NO_PROXY="*" no_proxy="*" pip install -e .
```

Or temporarily modify `C:\Users\WJN\AppData\Roaming\pip\pip.ini` to remove `index-url`.

### `ModuleNotFoundError: No module named 'langgraph'`

The project requires `langgraph>=0.4.8`. If your PyPI mirror doesn't have this version, try installing from the official index:

```bash
pip install -i https://pypi.org/simple/ --trusted-host pypi.org langgraph
```

### Python version too old (3.8)

The project requires Python >= 3.10. Install a newer Python:

```bash
# Via winget
winget install Python.Python.3.12

# Or from https://www.python.org/downloads/
```

Then use `py -3.12` or update PATH.

### Data APIs not responding

A-stock data sources (mootdx, 东方财富, etc.) may be unreachable from outside China. Either:
- Run from a machine with China IP
- Connect via VPN/proxy to China

### `safe_ticker_component` rejects your ticker

Use the 6-digit numeric code. For Chinese stock names, the system will auto-resolve to the 6-digit code. Exchange suffixes (`.SZ`, `.SH`) are also accepted.

```bash
# Valid
688017
600519.SH
000001.SZ
绿的谐波  # auto-resolved

# Invalid
AAPL  # US stock, use original TradingAgents
0700.HK  # HK stock, use original TradingAgents
```
