from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.config import config
from bot.database import DatabaseCache, database

db = database()


@Client.on_message(filters.user(config.ADMIN) & filters.command("add_bl"))
async def add_wl(_: Client, message: Message) -> Message:
    """Add a whitelist word to chat database

    Usage: /add_wl [chat id]
    """

    if not message.command[2:]:
        return await message.reply("Provide a channel id and word")

    chat_id = message.command[1]

    if not chat_id.startswith("-"):
        return await message.reply("Provide a proper channel id")

    word = " ".join(message.command[2:])
    channels = await db.add_bl(chat_id=int(chat_id), word=word)

    if channels:
        await DatabaseCache.load_cache()
    return await message.reply(f"**Added:**\n>{word}\nTo whitelist: {channels}")
