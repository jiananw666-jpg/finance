---
name: trading-agents-astock
description: A-share (A股) multi-agent investment research using 7 AI analysts with bull/bear debate and risk assessment. Analyzes Chinese stocks with local data sources (龙虎榜, 游资, 解禁, mootdx K-line, 东方财富, 同花顺). Trigger when the user asks for A-stock analysis, stock research, stock recommendations, or wants to analyze a specific A-stock code (6-digit code like 688017, 600519). Supports any date. Requires Python >= 3.10 and LLM API key (MiniMax/DeepSeek/Qwen/OpenAI/Anthropic/Google).
metadata:
  openclaw:
    emoji: "📈"
    requires:
      bins: ["python3"]
      env: []
    install:
      - id: "clone-repo"
        kind: "shell"
        command: "git clone https://github.com/simonlin1212/TradingAgents-astock.git D:/workspace/TradingAgents-astock"
        label: "Clone TradingAgents-astock repository"
      - id: "install-deps"
        kind: "shell"
        command: "cd D:/workspace/TradingAgents-astock && pip install -r requirements.txt"
        label: "Install Python dependencies"
---

# TradingAgents-Astock — A股多Agent投研

基于 [TradingAgents](https://github.com/TauricResearch/TradingAgents) 的 A 股深度特化 fork。**7 位 AI 分析师** + 多空辩论 + 三方风险评估，输出 Buy/Hold/Sell 决策。

## 架构

```
7 分析师生成报告 → Bull vs Bear 辩论 → Research Manager 整合
                                            ↓
        Portfolio Manager ← 三方风险评估 ← Trader (T+1/涨停/最小手数/交易时段)
            ↓
    Buy/Hold/Sell + 仓位
```

## 7 位分析师

| 分析师 | 职责 | 数据工具 |
|--------|------|---------|
| 📊 市场分析师 | K线形态、技术指标、量价分析 | `get_stock_data`, `get_indicators` |
| 📲 情绪分析师 | 社交媒体情绪、散户讨论热度 | `get_news` |
| 📰 新闻分析师 | 行业新闻、公告、内幕交易 | `get_news`, `get_global_news`, `get_insider_transactions` |
| 📋 基本面分析师 | 财报三表、盈利预测、行业对比 | `get_fundamentals`, `get_balance_sheet`, `get_cashflow` |
| 🏛️ 政策分析师 ⚡ | 监管政策、产业政策、窗口指导 | `get_news`, `get_global_news` |
| 💰 游资追踪师 ⚡ | 龙虎榜、北向资金、概念板块、资金流 | `get_dragon_tiger_board`, `get_northbound_flow`, `get_concept_blocks` |
| 🔒 解禁监控师 ⚡ | 限售股解禁、大股东减持、股权质押 | `get_lockup_expiry`, `get_insider_transactions` |

⚡ = A 股特化角色（原版没有）

## A 股数据源（全部免费，直连 HTTP）

| 数据源 | 协议 | 内容 |
|--------|------|------|
| mootdx | TCP 7709 | OHLCV K线、财务快照、F10 文本 |
| 腾讯财经 | HTTP | PE/PB/市值/换手率 |
| 东方财富 | HTTP | 龙虎榜、限售解禁、板块行情、资金流 |
| 新浪财经 | HTTP | K线历史、财报三表 |
| 同花顺 | HTTP | EPS 一致预期、热股题材 |
| 财联社 | HTTP | 全球财经快讯 |
| 百度股市通 | HTTP | 概念板块归属 |

## 支持的 LLM 厂商

| 厂商 | 配置方式 |
|------|---------|
| MiniMax（推荐） | `MINIMAX_API_KEY` |
| DeepSeek | `DEEPSEEK_API_KEY` |
| Qwen (DashScope) | `DASHSCOPE_API_KEY` |
| OpenAI | `OPENAI_API_KEY` |
| Anthropic | `ANTHROPIC_API_KEY` |
| Google Gemini | `GOOGLE_API_KEY` |
| xAI Grok | `XAI_API_KEY` |
| Ollama (本地) | 无需 API Key |
| ZhiPu GLM | `ZHIPU_API_KEY` |

## 快速开始

### 单只股票分析

```bash
# 分析 688017（绿的谐波），日期 2026-05-12
python3 {baseDir}/scripts/analyze.py 688017 2026-05-12

# 指定 LLM 厂商和模型
python3 {baseDir}/scripts/analyze.py 600519 2026-05-12 \
  --provider minimax \
  --deep-model MiniMax-M2.7 \
  --quick-model MiniMax-M2.7-highspeed

# 中文输出
python3 {baseDir}/scripts/analyze.py 000001 2026-05-12 \
  --provider deepseek \
  --model deepseek-chat \
  --lang Chinese

# 选择特定分析师
python3 {baseDir}/scripts/analyze.py 688017 2026-05-12 \
  --analysts market,fundamentals,hot_money

# JSON 输出（方便程序处理）
python3 {baseDir}/scripts/analyze.py 688017 2026-05-12 --json
```

### 使用 Anthropic Claude

```bash
python3 {baseDir}/scripts/analyze.py 688017 2026-05-12 \
  --provider anthropic \
  --deep-model claude-sonnet-4-6 \
  --quick-model claude-sonnet-4-6
```

### 使用代理/自定义 API 端点

```bash
python3 {baseDir}/scripts/analyze.py 688017 2026-05-12 \
  --provider openai \
  --backend-url https://your-proxy.com/v1
```

## 输出示例

```
📊 7/7 analysts completed | LLM: 42 calls | ⏱ 12:34

=== 最终决策 ===
股票: 688017 (绿的谐波)
日期: 2026-05-12
决策: BUY
信心: 中等偏高
建议仓位: 15%
止损: 68.50
目标价: 82.00

=== 核心逻辑 ===
1. 市场面：日线MACD金叉，突破20日均线
2. 游资面：龙虎榜显示机构净买入
3. 基本面：Q1毛利率改善，订单可见度提升
4. 政策面：机器人产业政策持续利好
5. 风险：近期解禁压力、T+1流动性限制
```

## 配置

### 环境变量 (~/.tradingagents/.env)

```bash
# LLM API Keys（至少配一个）
MINIMAX_API_KEY=sk-xxx
DEEPSEEK_API_KEY=sk-xxx
OPENAI_API_KEY=sk-xxx
ANTHROPIC_API_KEY=sk-ant-xxx

# 可选：自定义结果存储路径
TRADINGAGENTS_RESULTS_DIR=~/.tradingagents/logs
TRADINGAGENTS_CACHE_DIR=~/.tradingagents/cache
```

### 通过 OpenClaw config 配置

也可以在 OpenClaw 的配置中设置 API keys，skill 会自动读取。

## 前置条件

- Python >= 3.10
- pip install 依赖正常（如网络受限，可参考 `references/troubleshooting.md`）
- 至少一个 LLM API Key

## 免责声明

⚠️ **本工具仅供学习研究与技术演示，不构成任何投资建议。** 投资有风险，决策请咨询持牌专业机构。AI 生成的分析可能存在错误或偏差，不保证准确性。
