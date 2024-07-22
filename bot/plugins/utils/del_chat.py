from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.config import config
from bot.database import DatabaseCache, database

db = database()


@Client.on_message(filters.user(config.ADMIN) & filters.command("del_chat"))
async def del_chat(client: Client, message: Message) -> Message:
    """Add a channel to database.

    Usage: /add_chat [channel invite]
    """
    if not message.command[1:]:
        return await message.reply("Provide a channel invite")

    chat = await client.get_chat(message.command[1])
    del_chat_from_db = await db.del_chat(chat_id=chat.id)  # pyright: ignore[reportAttributeAccessIssue]

    if del_chat_from_db:
        await DatabaseCache.load_cache()
    return await message.reply(f"Added: {del_chat_from_db}")
