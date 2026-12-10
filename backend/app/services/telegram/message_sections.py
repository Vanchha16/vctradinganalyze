"""Presentation-only formatting for Telegram signal messages (docs/57 §6).

Every function here reads already-persisted values (`Signal`, `AIAnalysis`,
`Asset`) and turns them into MarkdownV2 text - none of them decide, score,
or recompute anything. Kept intentionally compact/mobile-friendly per the
user's latest layout spec: header, trade setup, risk management,
timestamp, footer - no chart, no evidence bullets, no market/news
context.
"""

import re
from datetime import datetime
from decimal import ROUND_HALF_UP, Decimal

from app.models.ai_analysis import AIAnalysis
from app.models.asset import Asset
from app.models.ea_execution_event import EaExecutionEvent
from app.models.ea_token import EaToken
from app.models.enums import MarketType, SignalStatus, SignalType
from app.models.signal import Signal
from app.services.signal.rule_based import RULE_BASED_STRATEGIES
from app.utils.time import as_aware_utc

_SEPARATOR = "━━━━━━━━━━━━━━━━━━"

# MarkdownV2 requires escaping these literal characters outside of an
# already-applied entity - values interpolated into the signal message
# (symbol, price strings) are free text from elsewhere in the system and
# must be escaped before sending.
_MARKDOWN_V2_SPECIAL_CHARS = r"_*[]()~`>#+-=|{}.!"

#: ADR-137: display-only decimal places per asset, standard FX
#: convention (5dp forex, 3dp JPY-quoted pairs) - a forex signal whose
#: stop loss equals its entry at 2dp reads as broken (docs/03's stored
#: `Numeric(20, 8)` carries far more precision than that). Metal/Crypto/
#: Index keep the prior 2dp behaviour, which was already correct for them.
_JPY_QUOTE_CURRENCY = "JPY"
_FOREX_DECIMAL_PLACES = 5
_FOREX_JPY_DECIMAL_PLACES = 3
_DEFAULT_DECIMAL_PLACES = 2


def escape_markdown_v2(text: str) -> str:
    return re.sub(f"([{re.escape(_MARKDOWN_V2_SPECIAL_CHARS)}])", r"\\\1", text)


def _decimal_places(asset: Asset) -> int:
    if asset.market_type != MarketType.FOREX:
        return _DEFAULT_DECIMAL_PLACES
    if asset.quote_currency == _JPY_QUOTE_CURRENCY:
        return _FOREX_JPY_DECIMAL_PLACES
    return _FOREX_DECIMAL_PLACES


def _format_price(value: Decimal, asset: Asset) -> str:
    """Rounds to the asset's display precision (ADR-137) - the
    underlying stored `Decimal` value is untouched, this only affects
    what's rendered into the message text."""
    quantize = Decimal(1).scaleb(-_decimal_places(asset))
    return str(Decimal(value).quantize(quantize, rounding=ROUND_HALF_UP))


def _display_symbol(asset: Asset) -> str:
    if asset.base_currency and asset.quote_currency:
        return f"{asset.base_currency}/{asset.quote_currency}"
    return asset.symbol


def _title_case(raw: str) -> str:
    return raw.replace("_", " ").title()


def render_header(signal: Signal, asset: Asset) -> str:
    emoji = "🟢" if signal.signal_type == SignalType.BUY else "🔴"
    direction = escape_markdown_v2(signal.signal_type.value.upper())
    symbol = escape_markdown_v2(_display_symbol(asset))
    return f"{_SEPARATOR}\n{emoji} {direction} • {symbol}\n{_SEPARATOR}"


#: Rule-based strategies (`app/services/signal/rule_based.py`) have no
#: confidence score; their stored 0 means "not applicable", so it is never
#: shown as "0%".
RULE_BASED_CONFIDENCE = "N/A — Rule-based"


def confidence_text(signal: Signal) -> str:
    """The confidence as shown to people: a percentage, or "N/A" for a
    rule-based signal. Presentation only - the stored value is untouched."""
    if signal.strategy in RULE_BASED_STRATEGIES:
        return RULE_BASED_CONFIDENCE
    return f"{signal.confidence:.0f}%"


def _field(label: str, value: str) -> str:
    # The label is escaped too: an unescaped "-" in "Last check-in" made
    # Telegram reject every EA OFFLINE alert (production, 2026-09-14).
    return f"{escape_markdown_v2(label)} : {escape_markdown_v2(value)}"


def render_trade_setup(signal: Signal, asset: Asset) -> str:
    lines = [
        _field("⏰ Timeframe", signal.timeframe.value.upper()),
        "",
        _field("🎯 Entry", _format_price(signal.entry_price, asset)),
        "",
        _field("🛑 Stop Loss", _format_price(signal.stop_loss, asset)),
        "",
        _field("💰 Take Profit", _format_price(signal.take_profit, asset)),
        "",
        _field("⚖️ Risk Reward", f"1 : {signal.risk_reward:.1f}"),
        "",
        _field("🎯 Confidence", confidence_text(signal)),
    ]
    return "\n".join(lines)


def render_risk_management(signal: Signal, analysis: AIAnalysis) -> str:
    position = (
        _title_case(analysis.execution_guidance) if analysis.execution_guidance else "Not Available"
    )
    risk_label = _title_case(analysis.risk_level) if analysis.risk_level else "Not Available"
    lines = [
        _SEPARATOR,
        "🛡️ Risk Management",
        _SEPARATOR,
        "",
        _field("📌 Recommended Position", position),
        "",
        _field("⚖️ Expected RR", f"1 : {signal.risk_reward:.1f}"),
        "",
        _field("⚠️ Max Drawdown Risk", risk_label),
        "",
        # ADR-147 - the operator asked that a delivered signal say which
        # strategy analysed it. "Not Available" when every strategy was
        # rejected, matching how position/risk already report absence,
        # rather than inventing a plausible-looking label.
        _field(
            "🧭 Strategy",
            _title_case(signal.strategy) if signal.strategy else "Not Available",
        ),
    ]
    return "\n".join(lines)


def render_timestamp(generated_at: datetime) -> str:
    return f"🕒 {escape_markdown_v2(generated_at.strftime('%Y-%m-%d %H:%M UTC'))}"


def compose_signal_message(
    signal: Signal, analysis: AIAnalysis, asset: Asset, *, now: datetime
) -> str:
    """Assembles the full message from independent, individually-testable
    sections (docs/57 §6)."""
    sections = [
        render_header(signal, asset),
        render_trade_setup(signal, asset),
        render_risk_management(signal, analysis),
        render_timestamp(now),
    ]
    return "\n\n".join(sections)


def render_outcome_header(signal: Signal, asset: Asset) -> str:
    hit_tp = signal.status == SignalStatus.SUCCESSFUL
    emoji = "✅" if hit_tp else "❌"
    label = "TAKE PROFIT HIT" if hit_tp else "STOP LOSS HIT"
    symbol = escape_markdown_v2(_display_symbol(asset))
    return f"{_SEPARATOR}\n{emoji} {label} • {symbol}\n{_SEPARATOR}"


def render_outcome_result(signal: Signal, asset: Asset) -> str:
    hit_tp = signal.status == SignalStatus.SUCCESSFUL
    closed_level_label = "💰 Take Profit" if hit_tp else "🛑 Stop Loss"
    closed_price = signal.take_profit if hit_tp else signal.stop_loss
    result_r = f"+{signal.risk_reward:.1f}R" if hit_tp else "-1.0R"

    lines = [
        _field("⏰ Timeframe", signal.timeframe.value.upper()),
        "",
        _field("🎯 Entry", _format_price(signal.entry_price, asset)),
        "",
        _field(closed_level_label, _format_price(closed_price, asset)),
        "",
        _field("📈 Result" if hit_tp else "📉 Result", result_r),
        "",
        _field("💵 P&L", f"{signal.profit_loss:+.2f}" if signal.profit_loss is not None else "N/A"),
    ]
    return "\n".join(lines)


def compose_signal_outcome_message(signal: Signal, asset: Asset, *, now: datetime) -> str:
    """Follow-up message sent when a previously-delivered signal's price
    has touched its Take Profit or Stop Loss (docs/51 §10's deferred
    outcome-tracking work) - same layout style as `compose_signal_message`,
    reusing the same section-composition pattern."""
    sections = [
        render_outcome_header(signal, asset),
        render_outcome_result(signal, asset),
        render_timestamp(now),
    ]
    return "\n\n".join(sections)


def render_triggered_header(asset: Asset) -> str:
    symbol = escape_markdown_v2(_display_symbol(asset))
    return f"{_SEPARATOR}\n🔔 ENTRY CONFIRMED • {symbol}\n{_SEPARATOR}"


def render_triggered_body(signal: Signal, asset: Asset) -> str:
    lines = [
        _field("⏰ Timeframe", signal.timeframe.value.upper()),
        "",
        _field("🎯 Entry", _format_price(signal.entry_price, asset)),
        "",
        _field("🛑 Stop Loss", _format_price(signal.stop_loss, asset)),
        "",
        _field("💰 Take Profit", _format_price(signal.take_profit, asset)),
    ]
    return "\n".join(lines)


def compose_signal_triggered_message(signal: Signal, asset: Asset, *, now: datetime) -> str:
    """Sent the moment price first reaches `entry_price` (ACTIVE ->
    TRIGGERED, ADR-137) - i.e. the trade has actually gone live. Reverses
    ADR-137 §3.5's original "no message on bare TRIGGERED" decision, per
    explicit operator request (2026-08-07): the entry-created message
    alone left subscribers unable to tell "called" apart from "live"
    without watching the app. Same layout style as the other two signal
    messages."""
    sections = [
        render_triggered_header(asset),
        render_triggered_body(signal, asset),
        render_timestamp(now),
    ]
    return "\n\n".join(sections)


#: Shown when a cancelled signal carries no reason of its own.
_DEFAULT_CANCELLED_REASON = "Cancelled before it filled."


def render_cancelled_header(asset: Asset) -> str:
    symbol = escape_markdown_v2(_display_symbol(asset))
    return f"{_SEPARATOR}\n🚫 SIGNAL CANCELLED • {symbol}\n{_SEPARATOR}"


def render_cancelled_body(signal: Signal, asset: Asset) -> str:
    lines = [
        _field("📌 Signal", signal.signal_type.value.upper()),
        "",
        _field("⏰ Timeframe", signal.timeframe.value.upper()),
        "",
        _field("🎯 Entry", _format_price(signal.entry_price, asset)),
        "",
        escape_markdown_v2(signal.status_reason or _DEFAULT_CANCELLED_REASON),
    ]
    return "\n".join(lines)


def compose_signal_cancelled_message(signal: Signal, asset: Asset, *, now: datetime) -> str:
    """Sent when a signal subscribers were already sent is cancelled before
    it filled - replaced by a newer confirmed signal (ADR-168) or cancelled
    from the website (ADR-169). The signal's `status_reason` says which.
    Anyone who placed the order by hand should remove it. Same layout style
    as the other signal messages."""
    sections = [
        render_cancelled_header(asset),
        render_cancelled_body(signal, asset),
        render_timestamp(now),
    ]
    return "\n\n".join(sections)


# --- ADR-170: the operator's own account and terminals -------------------
# Sent only to super admins, never broadcast like the signal messages above.

_EA_EVENT_TITLES = {
    "order_placed": "📥 ORDER PLACED",
    "order_skipped": "⏭️ ORDER SKIPPED",
    "order_rejected": "⛔ ORDER REJECTED",
    "order_cancelled": "🗑️ ORDER CANCELLED",
    "position_opened": "🎯 ORDER FILLED",
}
_EA_ORDER_TYPES = {
    "buy": "BUY",
    "sell": "SELL",
    "buy_limit": "BUY LIMIT",
    "sell_limit": "SELL LIMIT",
}
_EA_CLOSE_REASONS = {
    "tp": "Take profit",
    "sl": "Stop loss",
    "stop_out": "Stop out (margin)",
    "manual": "Closed by hand",
    "expert": "Closed by an EA",
    "other": "Other",
}
#: Event types whose `message` explains what happened (why it was skipped,
#: refused or cancelled). For the others it adds nothing.
_EA_EXPLAINED_EVENTS = frozenset({"order_skipped", "order_rejected", "order_cancelled"})


def _broker_price(value: Decimal) -> str:
    """A broker price as reported, without trailing zeros (4339.670 -> 4339.67)."""
    return f"{Decimal(value).normalize():f}"


def _money(value: Decimal | None, currency: str | None) -> str:
    amount = f"{Decimal(value or 0):.2f}"
    return f"{amount} {currency}" if currency else amount


def _ea_header(title: str, subject: str) -> str:
    return f"{_SEPARATOR}\n{title} • {escape_markdown_v2(subject)}\n{_SEPARATOR}"


def _ea_event_title(event: EaExecutionEvent) -> str:
    if event.event_type != "position_closed":
        return _EA_EVENT_TITLES.get(event.event_type, escape_markdown_v2(event.event_type.upper()))
    if event.profit is None or event.profit == 0:
        return "➖ TRADE CLOSED"
    return "✅ TRADE CLOSED" if event.profit > 0 else "❌ TRADE CLOSED"


def render_ea_event_body(event: EaExecutionEvent, signal_type: SignalType | None) -> str:
    closed = event.event_type == "position_closed"
    fields: list[str] = []
    if signal_type is not None:
        fields.append(_field("📌 Signal", signal_type.value.upper()))
    if event.order_type:
        order = _EA_ORDER_TYPES.get(event.order_type, event.order_type.upper())
        fields.append(_field("🧾 Order", order))
    if event.volume is not None:
        fields.append(_field("📦 Lot", f"{Decimal(event.volume):.2f}"))
    if event.price is not None:
        label = "🏁 Close price" if closed else "🎯 Price"
        fields.append(_field(label, _broker_price(event.price)))
    if event.stop_loss is not None:
        fields.append(_field("🛑 Stop Loss", _broker_price(event.stop_loss)))
    if event.take_profit is not None:
        fields.append(_field("💰 Take Profit", _broker_price(event.take_profit)))
    if closed:
        reason = _EA_CLOSE_REASONS.get(event.close_reason or "other", "Other")
        fields.append(_field("📍 Closed by", reason))
        if event.profit is not None:
            profit = f"{Decimal(event.profit):+.2f}"
            fields.append(_field("💵 Profit", f"{profit} {event.currency or ''}".strip()))
    if event.message and event.event_type in _EA_EXPLAINED_EVENTS:
        fields.append(escape_markdown_v2(event.message))
    fields.append(_field("🖥️ Terminal", f"{event.token_name} · {event.account_login}"))
    return "\n\n".join(fields)


def compose_ea_event_message(event: EaExecutionEvent, signal_type: SignalType | None) -> str:
    """What a live EA did on the account: an order placed, skipped, refused or
    cancelled, a fill, or a close with its profit (ADR-170). Timestamped with
    when it happened, which can be earlier than when the terminal reported it."""
    sections = [
        _ea_header(_ea_event_title(event), event.broker_symbol),
        render_ea_event_body(event, signal_type),
        render_timestamp(as_aware_utc(event.occurred_at)),
    ]
    return "\n\n".join(sections)


def _ea_mode(token: EaToken) -> str:
    if token.effective_paused:
        return "Paused"
    if token.effective_dry_run is False:
        return "LIVE"
    return "Dry run" if token.effective_dry_run else "Not reported"


def _last_check_in(token: EaToken, now: datetime) -> str:
    if token.last_used_at is None:
        return "Never"
    seen = as_aware_utc(token.last_used_at)
    minutes = max(0, int((now - seen).total_seconds() // 60))
    return f"{seen:%Y-%m-%d %H:%M} UTC ({minutes} min ago)"


def compose_ea_offline_message(token: EaToken, *, now: datetime) -> str:
    """ADR-170 - the terminal stopped polling while the market is open."""
    body = "\n\n".join(
        [
            _field("🕒 Last check-in", _last_check_in(token, now)),
            _field("⚙️ Mode", _ea_mode(token)),
            escape_markdown_v2(
                "It is not trading new signals or cancelling its unfilled orders. "
                "Orders already at the broker keep their stop loss and take profit. "
                "Check that MT5 is running with Algo Trading on. "
                "If this terminal is no longer used, revoke its token."
            ),
        ]
    )
    return "\n\n".join([_ea_header("⚠️ EA OFFLINE", token.name), body, render_timestamp(now)])


def compose_ea_back_online_message(token: EaToken, *, now: datetime) -> str:
    """ADR-170 - the first poll after an offline alert."""
    body = "\n\n".join(
        [
            _field("🕒 Checked in", _last_check_in(token, now)),
            _field("⚙️ Mode", _ea_mode(token)),
        ]
    )
    return "\n\n".join([_ea_header("✅ EA BACK ONLINE", token.name), body, render_timestamp(now)])


def compose_ea_loss_limit_message(token: EaToken, *, now: datetime) -> str:
    """ADR-170 - the EA's daily loss limit stopped new orders for the day."""
    body = "\n\n".join(
        [
            _field("📉 Lost today", _money(token.ea_daily_loss, token.ea_currency)),
            _field("🧱 Daily limit", _money(token.ea_daily_loss_limit, token.ea_currency)),
            escape_markdown_v2(
                "No new orders until the broker's next trading day, and its unfilled "
                "orders are cancelled. Open trades keep their stop loss and take profit."
            ),
        ]
    )
    return "\n\n".join(
        [_ea_header("🛑 DAILY LOSS LIMIT REACHED", token.name), body, render_timestamp(now)]
    )


def _newest_candle(newest: datetime | None, now: datetime) -> str:
    if newest is None:
        return "None stored"
    seen = as_aware_utc(newest)
    minutes = max(0, int((now - seen).total_seconds() // 60))
    return f"{seen:%Y-%m-%d %H:%M} UTC ({minutes} min ago)"


def compose_market_data_stale_message(
    symbol: str, newest: datetime | None, *, now: datetime
) -> str:
    """ADR-188 - no new M1 candle for a while the market is open."""
    body = "\n\n".join(
        [
            _field("🕒 Newest M1 candle", _newest_candle(newest, now)),
            escape_markdown_v2(
                "No signals or analyses are being made for this symbol. Check the "
                "market data key and quota on the admin API keys page, and the "
                "worker's log."
            ),
        ]
    )
    return "\n\n".join([_ea_header("⚠️ PRICES STOPPED", symbol), body, render_timestamp(now)])


def compose_market_data_resumed_message(
    symbol: str, newest: datetime | None, *, now: datetime
) -> str:
    """ADR-188 - candles arriving again after a stale alert."""
    body = _field("🕒 Newest M1 candle", _newest_candle(newest, now))
    return "\n\n".join([_ea_header("✅ PRICES BACK", symbol), body, render_timestamp(now)])


__all__ = [
    "compose_ea_back_online_message",
    "compose_ea_event_message",
    "compose_ea_loss_limit_message",
    "compose_ea_offline_message",
    "compose_market_data_resumed_message",
    "compose_market_data_stale_message",
    "compose_signal_message",
    "compose_signal_cancelled_message",
    "compose_signal_outcome_message",
    "compose_signal_triggered_message",
    "escape_markdown_v2",
    "render_header",
    "render_outcome_header",
    "render_cancelled_body",
    "render_cancelled_header",
    "render_ea_event_body",
    "render_outcome_result",
    "render_risk_management",
    "render_timestamp",
    "render_trade_setup",
    "render_triggered_body",
    "render_triggered_header",
]
