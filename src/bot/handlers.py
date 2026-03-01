"""Telegram command and message handlers."""

import logging

from telegram import Update
from telegram.ext import ContextTypes

from security.auth import AuthMiddleware
from security.rate_limiter import RateLimiter
from security.input_validator import InputValidator
from security.audit_logger import AuditLogger
from bot.keyboards import job_selection_keyboard, gig_selection_keyboard

logger = logging.getLogger(__name__)

auth = AuthMiddleware()
rate_limiter = RateLimiter()
validator = InputValidator()
audit = AuditLogger()


def _get_router(context: ContextTypes.DEFAULT_TYPE):
    return context.bot_data.get("router")


# ── /start ─────────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "👋 *AI Agent Workspace v2.0*\n\n"
        "Commands:\n"
        "`/jobs <query>` — search jobs\n"
        "`/apply <n>` — apply to job #n\n"
        "`/gigs <query>` — search Upwork gigs\n"
        "`/briefing` — get daily briefing now\n"
        "`/trade <symbol>` — get trade signal\n"
        "`/trade stop` — kill switch (stop all trading)\n"
        "`/status` — system health\n"
        "`/help` — this message",
        parse_mode="Markdown",
    )


# ── /help ──────────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await cmd_start(update, context)


# ── /status ───────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_status(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    router = _get_router(context)
    if router:
        status = await router.get_status()
        await update.message.reply_text(status, parse_mode="Markdown")
    else:
        await update.message.reply_text("Status unavailable.")


# ── /jobs ──────────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_jobs(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not rate_limiter.is_allowed(user_id):
        await update.message.reply_text("⏳ Too many requests. Please wait.")
        return

    query = " ".join(context.args) if context.args else ""
    audit.log_command(user_id, "/jobs", query)

    router = _get_router(context)
    if router:
        jobs = await router.search_jobs(query)
        context.user_data["pending_jobs"] = jobs
        if jobs:
            text = "\n".join(
                f"{i+1}. *{j['title']}* @ {j['company']} [{j['location']}]"
                for i, j in enumerate(jobs)
            )
            await update.message.reply_text(
                f"Found {len(jobs)} jobs:\n\n{text}\n\nSelect one to apply:",
                parse_mode="Markdown",
                reply_markup=job_selection_keyboard(jobs),
            )
        else:
            await update.message.reply_text("No jobs found for that query.")
    else:
        await update.message.reply_text("Job engine not available.")


# ── /apply ─────────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_apply(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not context.args:
        await update.message.reply_text("Usage: `/apply <job_number>`", parse_mode="Markdown")
        return

    try:
        job_index = int(context.args[0]) - 1
    except ValueError:
        await update.message.reply_text("Invalid job number.")
        return

    jobs = context.user_data.get("pending_jobs", [])
    if job_index < 0 or job_index >= len(jobs):
        await update.message.reply_text("Job not found. Run `/jobs` first.", parse_mode="Markdown")
        return

    job = jobs[job_index]
    audit.log_command(user_id, "/apply", str(job_index + 1))
    await update.message.reply_text(f"⏳ Applying to *{job['title']}*...", parse_mode="Markdown")

    router = _get_router(context)
    if router:
        result = await router.apply_to_job(job)
        await update.message.reply_text(result, parse_mode="Markdown")
    else:
        await update.message.reply_text("Job application engine not available.")


# ── /gigs ──────────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_gigs(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    if not rate_limiter.is_allowed(user_id):
        await update.message.reply_text("⏳ Too many requests. Please wait.")
        return

    query = " ".join(context.args) if context.args else ""
    audit.log_command(user_id, "/gigs", query)

    router = _get_router(context)
    if router:
        gigs = await router.search_gigs(query)
        context.user_data["pending_gigs"] = gigs
        if gigs:
            text = "\n".join(
                f"{i+1}. *{g['title'][:50]}* — ${g.get('budget', '?')}"
                for i, g in enumerate(gigs)
            )
            await update.message.reply_text(
                f"Found {len(gigs)} gigs:\n\n{text}",
                parse_mode="Markdown",
                reply_markup=gig_selection_keyboard(gigs),
            )
        else:
            await update.message.reply_text("No gigs found.")
    else:
        await update.message.reply_text("Freelance engine not available.")


# ── /briefing ─────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_briefing(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    audit.log_command(user_id, "/briefing")
    await update.message.reply_text("⏳ Generating briefing...")

    router = _get_router(context)
    if router:
        briefing = await router.generate_briefing()
        await update.message.reply_text(briefing, parse_mode="Markdown")
    else:
        await update.message.reply_text("Briefing engine not available.")


# ── /trade ────────────────────────────────────────────────────────────────────

@auth.require_auth
async def cmd_trade(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id
    args = context.args or []

    if args and args[0].lower() == "stop":
        audit.log_command(user_id, "/trade", "stop")
        router = _get_router(context)
        if router:
            await router.trading_kill_switch()
        await update.message.reply_text("🛑 Trading stopped. All positions will be monitored but no new trades.")
        return

    symbol = args[0].upper() if args else "BTC"
    audit.log_command(user_id, "/trade", symbol)
    await update.message.reply_text(f"⏳ Analyzing {symbol}...")

    router = _get_router(context)
    if router:
        signal = await router.get_trade_signal(symbol, update.effective_chat.id, context)
        await update.message.reply_text(signal["message"], parse_mode="Markdown",
                                        reply_markup=signal.get("keyboard"))
    else:
        await update.message.reply_text("Trading engine not available.")


# ── Free-text message handler ─────────────────────────────────────────────────

@auth.require_auth
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user_id = update.effective_user.id

    if not rate_limiter.is_allowed(user_id):
        await update.message.reply_text("⏳ Too many messages. Please wait a moment.")
        return

    text = update.message.text or ""
    valid, error = validator.validate(text)
    if not valid:
        await update.message.reply_text(f"⚠️ {error}")
        return

    text = validator.sanitize(text)
    router = _get_router(context)
    if router:
        response = await router.handle_conversation(user_id, text)
        await update.message.reply_text(response, parse_mode="Markdown")
    else:
        await update.message.reply_text("Agent not available right now.")
