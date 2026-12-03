# Original credit: @VJ_Botz
from urllib.parse import urlencode

from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup


@Client.on_message(filters.command(["share_text", "share", "sharetext"]))
async def share_text(client, message):
    replied = message.reply_to_message
    parts = (message.text or "").split(maxsplit=1)
    text = (parts[1] if len(parts) > 1 else
            (replied.text or replied.caption or "") if replied else "")
    if not text.strip():
        await message.reply_text("Reply to a text message with /share or use /share your text.")
        return
    link = "https://t.me/share/url?" + urlencode({"url": "", "text": text})
    await message.reply_text(
        "Your sharing link:",
        reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Share", url=link)]]),
    )
