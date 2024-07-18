from pyrogram import filters
from pyrogram.client import Client
from pyrogram.errors import UserAlreadyParticipant
from pyrogram.types import Message

from bot.database import DatabaseCache


@Client.on_message(filters.me & filters.command("add_chat"))
async def add_chat(client: Client, message: Message) -> Message:
    """Add a channel to database.

    Usage: /add_chat [channel invite]
    """
    if not message.command[1:]:
        return await message.reply("Provide a channel invite")
    try:
        chat = await client.join_chat(message.command[1])
    except UserAlreadyParticipant:
        chat = await client.get_chat(message.command[1])

    add_chat_to_db = await DatabaseCache.add_chat(chat_id=chat.id, chat_name=chat.title)  # pyright: ignore[reportAttributeAccessIssue]
    return await message.reply(f"Added: {add_chat_to_db}")
