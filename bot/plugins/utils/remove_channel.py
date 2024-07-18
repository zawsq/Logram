from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.database import DatabaseCache


@Client.on_message(filters.me & filters.command("add_chat"))
async def del_chat(client: Client, message: Message) -> Message:
    """Add a channel to database.

    Usage: /add_chat [channel invite]
    """
    if not message.command[1:]:
        return await message.reply("Provide a channel invite")

    chat = await client.get_chat(message.command[1])
    add_chat_to_db = await DatabaseCache.del_chat(chat_id=chat.id)  # pyright: ignore[reportAttributeAccessIssue]
    return await message.reply(f"Added: {add_chat_to_db}")
