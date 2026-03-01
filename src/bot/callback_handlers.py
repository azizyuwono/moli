"""
InlineKeyboard callback handlers — trade approval, job/gig selection.

IntentStore safety loop (for jobs/gigs):
  1. User presses button  →  callback fires
  2. Intent created + confirmed (button press = human confirmation)
  3. is_safe_to_execute() checked (blocks double-press / duplicate)
  4. Action executed
  5. Intent marked as executed
"""

import logging

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


def _get_router(context: ContextTypes.DEFAULT_TYPE):
    return context.bot_data.get("router")


# ── Trade callbacks ────────────────────────────────────────────────────────────

async def handle_trade_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle trade approve/reject callbacks. Safety is in TradingCrew._pending_trades."""
    query = update.callback_query
    await query.answer()

    parts = query.data.split(":")
    if len(parts) != 3:
        await query.edit_message_text("Invalid callback data.")
        return

    _, action, trade_id = parts
    router = _get_router(context)
    if router is None:
        await query.edit_message_text("Trading engine not available.")
        return

    if action == "approve":
        result = await router.execute_approved_trade(trade_id)
        value_tracker = router._get_value_tracker()
        value_tracker.record_action("trade_execute")
        await query.edit_message_text(f"✅ Trade executed:\n{result}")
    elif action == "reject":
        router.reject_trade(trade_id)
        await query.edit_message_text("❌ Trade rejected.")
    else:
        await query.edit_message_text("Unknown trade action.")


# ── Job callbacks ──────────────────────────────────────────────────────────────

async def handle_job_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle job selection. Button press = human confirmation → IntentStore loop."""
    query = update.callback_query
    await query.answer()

    parts = query.data.split(":")
    action = parts[1]

    if action == "cancel":
        await query.edit_message_text("Job search cancelled.")
        return

    job_index = int(parts[2])
    jobs = context.user_data.get("pending_jobs", [])
    if job_index >= len(jobs):
        await query.edit_message_text("Job no longer available.")
        return

    job = jobs[job_index]
    router = _get_router(context)
    if router is None:
        await query.edit_message_text("Job application engine not available.")
        return

    # IntentStore safety loop: button press is the human confirmation
    intent_store = getattr(router, "_intent", None)
    intent_id = None
    if intent_store:
        intent_id = intent_store.create(
            "job_application",
            {"job": job.get("title"), "company": job.get("company")},
        )
        intent_store.confirm(intent_id)  # button press = human confirmed
        safe, reason = intent_store.is_safe_to_execute(intent_id)
        if not safe:
            await query.edit_message_text(f"❌ Cannot execute: {reason}")
            return

    await query.edit_message_text(
        f"⏳ Applying to: *{job['title']}* @ {job['company']}...",
        parse_mode="Markdown",
    )

    result = await router.apply_to_job(job)

    if intent_store and intent_id:
        intent_store.mark_executed(intent_id)

    # Record economic cost for this action
    value_tracker = getattr(router, "_value_tracker", None)
    if value_tracker is None:
        value_tracker = router._get_value_tracker()
    value_tracker.record_action("job_application")

    await query.edit_message_text(f"✅ Applied!\n{result}", parse_mode="Markdown")


# ── Gig callbacks ──────────────────────────────────────────────────────────────

async def handle_gig_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle Upwork gig selection. Button press = human confirmation → IntentStore loop."""
    query = update.callback_query
    await query.answer()

    parts = query.data.split(":")
    action = parts[1]

    if action == "cancel":
        await query.edit_message_text("Gig search cancelled.")
        return

    gig_index = int(parts[2])
    gigs = context.user_data.get("pending_gigs", [])
    if gig_index >= len(gigs):
        await query.edit_message_text("Gig no longer available.")
        return

    gig = gigs[gig_index]
    router = _get_router(context)
    if router is None:
        await query.edit_message_text("Freelance engine not available.")
        return

    # IntentStore safety loop: button press is the human confirmation
    intent_store = getattr(router, "_intent", None)
    intent_id = None
    if intent_store:
        intent_id = intent_store.create(
            "gig_proposal",
            {"gig": gig.get("title")},
        )
        intent_store.confirm(intent_id)  # button press = human confirmed
        safe, reason = intent_store.is_safe_to_execute(intent_id)
        if not safe:
            await query.edit_message_text(f"❌ Cannot execute: {reason}")
            return

    await query.edit_message_text(
        f"⏳ Writing proposal for: *{gig['title']}*...",
        parse_mode="Markdown",
    )

    result = await router.apply_to_gig(gig)

    if intent_store and intent_id:
        intent_store.mark_executed(intent_id)

    # Record economic cost for this action
    value_tracker = getattr(router, "_value_tracker", None)
    if value_tracker is None:
        value_tracker = router._get_value_tracker()
    value_tracker.record_action("gig_proposal")

    await query.edit_message_text(f"✅ Proposal sent!\n{result}", parse_mode="Markdown")


# ── Dispatcher ─────────────────────────────────────────────────────────────────

async def callback_dispatcher(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Route callback queries to the appropriate handler."""
    query = update.callback_query
    if not query or not query.data:
        return

    prefix = query.data.split(":")[0]
    handlers = {
        "trade": handle_trade_callback,
        "job": handle_job_callback,
        "gig": handle_gig_callback,
    }

    handler = handlers.get(prefix)
    if handler:
        await handler(update, context)
    else:
        await query.answer("Unknown action.")
        logger.warning("Unknown callback prefix: %s", prefix)
