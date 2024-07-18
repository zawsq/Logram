from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.database import database

db = database()


@Client.on_message(filters.me & filters.command("get_chats"))
async def add_chat(_: Client, message: Message) -> Message:
    """Add a channel to database.

    Usage: /get_chats
    """

    channels = await db.get_chats()
    return await message.reply(f"```Channel list\n{channels}```")
