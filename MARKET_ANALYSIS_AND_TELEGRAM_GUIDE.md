# 📊 TradingAnalyze - Market Analysis, Telegram Signal Dispatch & Configuration Guide

This guide explains how the **TradingAnalyze** backend ingests market data, scores it, generates trading signals, posts them to a Telegram group/channel, and how to configure all of it.

> **Note:** This repo contains two parallel sets of service files (`forex_data.py`/`scanner.py`/`telegram_bot.py`/`strategies.py` vs. `market_data.py`/`signal_engine.py`/`telegram_service.py`). Only the second set is wired into `scheduler.py` and actually runs. This guide documents the **active** pipeline only.

---

## 1. 📈 How the System Analyzes the Market

```
╔═════════════════════════════════════════════════════════════════════════╗
║                      LIVE MARKET DATA FEEDS                             ║
║   Binance (crypto)  •  Twelve Data (forex/commodities)  •  Fallback sim ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║                    TECHNICAL INDICATOR ENGINE                           ║
║  • EMA (20, 50, 200) Trend Alignment   • RSI (14) Momentum              ║
║  • MACD (12/26/9) Crossovers           • Bollinger Bands (20, ±2σ)      ║
║  • ATR (14) — dynamic SL/TP sizing                                      ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║              TECHNICAL SCORE (0–100, baseline 50)                       ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║                  CLAUDE AI SENTIMENT REASONING ENGINE                   ║
║  Technical score + indicators + recent news + upcoming econ events      ║
║  → {sentiment, confidence 0-100, reasoning text}                        ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║         COMBINED SCORE → BUY / SELL / HOLD + SL/TP + Risk Level         ║
╚═════════════════════════════════════════════════════════════════════════╝
                                    │
                                    ▼
╔═════════════════════════════════════════════════════════════════════════╗
║                      DISPATCH & ALERT SYSTEM                            ║
║              Database (Signal table)  •  Telegram Group/Channel         ║
╚═════════════════════════════════════════════════════════════════════════╝
```

### Analysis Pipeline Step-by-Step

1. **Market Data Fetching** (`backend/app/services/market_data.py`)
   - Crypto pairs (`BTCUSD`, `ETHUSD`, …) → **Binance public API** (mapped e.g. `BTCUSD` → `BTCUSDT`).
   - Forex/commodities (`EURUSD`, `XAUUSD`, `SILVER`, …) → **Twelve Data API** (requires `TWELVE_DATA_API_KEY`).
   - If both fail or are unconfigured → realistic simulated OHLCV (random walk) so the system keeps running.
   - Up to 250 candles fetched per symbol; each candle + computed indicators saved to the `PriceSnapshot` table.

2. **Technical Indicators** (computed in `market_data.py`)
   - RSI (14), MACD (12/26/9), EMA (20/50/200), Bollinger Bands (20, ±2σ), ATR (14).

3. **Technical Scoring** (`backend/app/services/signal_engine.py` → `evaluate_technical_score`)
   Starts at 50, then adjusted:
   | Signal | Points |
   |---|---|
   | Full bullish/bearish EMA alignment (Price/EMA20/EMA50/EMA200) | ±20 |
   | Partial EMA alignment | ±10 |
   | RSI oversold (<30) / overbought (>70) | ±15 |
   | RSI mild bullish (50–65) / bearish (35–50) | ±5 |
   | MACD above/below signal line | ±10 |
   | Price at lower/upper Bollinger Band | ±10 |

4. **Claude AI Sentiment** (`query_claude_ai_analysis` in `signal_engine.py`)
   - Sends current price, technical score, indicator values, last 3 related news headlines, and next 2 high-impact economic events to Claude 3.5 Sonnet.
   - Expects JSON: `{"sentiment": "bullish|bearish|neutral", "confidence": 0-100, "reasoning": "..."}`.
   - **Fallback if API call fails:** tech score ≥65 → bullish (confidence = min(95, score+10)); ≤35 → bearish; else neutral (confidence 50).

5. **Combined Decision**
   ```
   combined_score = technical_score * 0.5 + ai_adjusted_score * 0.5
   ai_adjusted_score = ai_confidence            if sentiment == bullish
                      = 100 - ai_confidence      if sentiment == bearish
                      = 50                       if sentiment == neutral

   combined_score >= 65  → BUY   (confidence = min(98, combined_score))
   combined_score <= 35  → SELL  (confidence = min(98, 100 - combined_score))
   otherwise             → HOLD  (confidence = combined_score)
   ```

6. **Risk Level & SL/TP** (ATR-based)
   - Risk: ATR% of price >1.5% → HIGH, 0.6–1.5% → MEDIUM, ≤0.6% → LOW.
   - BUY: `SL = entry - 1.5×ATR`, `TP = entry + 3×ATR`. SELL is mirrored. HOLD has no SL/TP.

7. **Deduplication**
   - If an identical direction+symbol signal was created in the last 15 minutes, the existing one is reused instead of creating a duplicate (and it is not re-posted to Telegram).

---

## 2. 📲 How Signals Get Posted to Telegram

**File:** `backend/app/services/telegram_service.py` — `send_signal_telegram_alert(signal)`

- Called automatically right after a new `Signal` row is created in `signal_engine.py`.
- Skipped (with a log line) if `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` are unset or still the placeholder `your_...` values.
- Posts a plain **text** message (HTML `parse_mode`) via `POST https://api.telegram.org/bot<TOKEN>/sendMessage` — there is currently no chart image and no topic/thread support in the active code path.

### Message format sent

```
🤖 AI MARKET SIGNAL GENERATED

📊 Symbol: #XAUUSD
🎯 Action: 🟢 BUY
💵 Entry Price: 2420.50
🛑 Stop Loss: 2410.00
🎯 Take Profit: 2450.00

📈 Confidence: [████████░░] 82%
⚠️ Risk Level: ⚡ MEDIUM

🧠 AI Reason & Analysis:
"Gold shows bullish EMA alignment with RSI recovering from
oversold and positive macro sentiment ahead of CPI release."

⏰ Timestamp: 2026-08-12 15:30:00 UTC

───────────────────────
⚠️ Disclaimer: This signal is generated by an automated decision-support
engine. Not financial advice. Always perform your own risk management.
```

On success, Telegram's returned `message_id` is stored on the signal (`telegram_message_id`, `telegram_posted=True`).

---

## 3. ⏱️ Scheduling & Automation

**File:** `backend/app/services/scheduler.py` (APScheduler `BackgroundScheduler`, started from `main.py` on app boot)

| Job | Interval | What it does |
|---|---|---|
| `market_signal_job` | `POLLING_INTERVAL_MINUTES` (default 3 min) | Runs `run_signal_generation_pipeline()` — fetches data, scores, generates & posts signals for every active symbol |
| `economic_calendar_job` | interval × 5 (default 15 min) | Refreshes high-impact economic events (Finnhub) |
| `market_news_job` | interval × 3 (default 9 min) | Refreshes news + sentiment used as AI context |

---

## 4. ⚙️ Configuration Guide (`.env` File)

Create/edit a `.env` file in the project root. **Never commit real values** — only placeholders belong in source control or docs.

```ini
# ==========================================
# 1. FLASK APPLICATION SETTINGS
# ==========================================
FLASK_APP=backend.app.main
FLASK_ENV=development
SECRET_KEY=change-me-in-production
JWT_SECRET_KEY=change-me-in-production

# ==========================================
# 2. DATABASE CONFIGURATION
# ==========================================
# SQLite (local/dev default):
DATABASE_URL=sqlite:///trading_signal.db
# MySQL/Postgres (production):
# DATABASE_URL=mysql+pymysql://user:password@localhost:3306/trading_signal_db

# ==========================================
# 3. SIGNAL PIPELINE POLLING INTERVAL
# ==========================================
# Minutes between each market-data fetch + signal generation run
POLLING_INTERVAL_MINUTES=3

# ==========================================
# 4. TELEGRAM BOT INTEGRATION
# ==========================================
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here

# ==========================================
# 5. EXTERNAL API KEYS
# ==========================================
ANTHROPIC_API_KEY=your_anthropic_api_key_here      # Claude AI sentiment reasoning
TWELVE_DATA_API_KEY=your_twelve_data_api_key_here  # Forex/commodity OHLCV
ALPHA_VANTAGE_API_KEY=your_alpha_vantage_api_key_here  # configured, unused currently
FINNHUB_API_KEY=your_finnhub_api_key_here          # economic calendar + news
```

Crypto symbols need no API key (Binance public endpoints); only forex/commodity symbols require `TWELVE_DATA_API_KEY`.

---

## 5. 🛠️ Step-by-Step Telegram Bot Setup

1. **Create the bot** — message `@BotFather` on Telegram, send `/newbot`, follow the prompts, copy the token into `TELEGRAM_BOT_TOKEN`.
2. **Add the bot to your group/channel** and promote it to **Administrator** (needed to post messages).
3. **Get the chat ID:**
   - Send any message in the group.
   - Visit `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates` in a browser.
   - Copy the `chat.id` value (a negative number for groups, e.g. `-100xxxxxxxxxx`) into `TELEGRAM_CHAT_ID`.
4. Restart the backend — new signals will post automatically as soon as they're generated.

---

## 6. Runtime Configuration via API

Admin-only endpoints (JWT with `admin` role):

- `PATCH /api/admin/watchlist` — add / remove / toggle a monitored symbol (`{"ticker": "XRPUSD", "action": "add", "asset_type": "crypto"}`)
- `POST /api/admin/trigger-signal` — force an immediate run of the signal pipeline instead of waiting for the scheduler
- `GET /api/admin/stats` — dashboard totals + recent audit log

Default seeded symbols live in `backend/app/db_init.py`.

---

## 7. 🏃 Running & Testing

```powershell
# Terminal 1 - Backend API
python backend/app/main.py

# Terminal 2 - Frontend Dev Server
cd frontend
npm run dev
```

To force a signal generation + Telegram dispatch without waiting for the scheduler, either call `POST /api/admin/trigger-signal` as an admin, or use the **Admin Panel** in the web dashboard (`http://localhost:5173`).

---

## 8. Not Yet Wired Up

`backend/app/services/indicators.py` also contains Fair Value Gap (FVG), Break of Structure (BOS), and Change of Character (CHOCH) "Smart Money Concepts" detection functions, and separate legacy files (`forex_data.py`, `scanner.py`, `telegram_bot.py`, `strategies.py`, `chart_generator.py`) implement a photo-based, topic-aware Telegram dispatch with multi-TP levels. **None of this is called by the active scheduler/signal pipeline today** — only the RSI/MACD/EMA/Bollinger/ATR + Claude sentiment flow described above actually runs and posts to Telegram.
