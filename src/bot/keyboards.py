"""InlineKeyboard builders for interactive flows."""

from telegram import InlineKeyboardButton, InlineKeyboardMarkup


def trade_approval_keyboard(trade_id: str) -> InlineKeyboardMarkup:
    """Approve/Reject keyboard for trade signals."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Approve", callback_data=f"trade:approve:{trade_id}"),
            InlineKeyboardButton("❌ Reject", callback_data=f"trade:reject:{trade_id}"),
        ]
    ])


def job_selection_keyboard(jobs: list[dict]) -> InlineKeyboardMarkup:
    """List of jobs to select for application."""
    buttons = []
    for i, job in enumerate(jobs[:10]):  # max 10
        label = f"{i+1}. {job['title'][:30]} @ {job['company'][:20]}"
        buttons.append([InlineKeyboardButton(label, callback_data=f"job:select:{i}")])
    buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="job:cancel")])
    return InlineKeyboardMarkup(buttons)


def confirm_keyboard(action: str, item_id: str) -> InlineKeyboardMarkup:
    """Generic confirm/cancel."""
    return InlineKeyboardMarkup([
        [
            InlineKeyboardButton("✅ Confirm", callback_data=f"{action}:confirm:{item_id}"),
            InlineKeyboardButton("❌ Cancel", callback_data=f"{action}:cancel:{item_id}"),
        ]
    ])


def gig_selection_keyboard(gigs: list[dict]) -> InlineKeyboardMarkup:
    """Upwork gigs to apply to."""
    buttons = []
    for i, gig in enumerate(gigs[:8]):
        label = f"{i+1}. {gig['title'][:40]}"
        buttons.append([InlineKeyboardButton(label, callback_data=f"gig:select:{i}")])
    buttons.append([InlineKeyboardButton("❌ Cancel", callback_data="gig:cancel")])
    return InlineKeyboardMarkup(buttons)
