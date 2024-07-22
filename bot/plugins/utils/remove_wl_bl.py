from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.config import config
from bot.database import DatabaseCache, database

db = database()


@Client.on_message(filters.user(config.ADMIN) & filters.command("rm_wb"))
async def remove_blacklist_whitelist(_: Client, message: Message) -> Message:
    """Add a whitelist word to chat database

    Usage: /rm_wb [wl or wb] [word]
    """

    if not message.command[3:]:
        return await message.reply("Provide a either [wl or bl] and [word]")

    chat_id = message.command[1]

    if not chat_id.startswith("-"):
        return await message.reply("Provide a proper channel id")

    wl_bl = message.command[2]
    word = " ".join(message.command[3:])

    if wl_bl.lower() == "wl":
        rm = await db.remove_wl(chat_id=int(int(chat_id)), word=word)
    elif wl_bl.lower() == "bl":
        rm = await db.remove_bl(chat_id=int(int(chat_id)), word=word)
    else:
        return await message.reply("Only choose between [wl & bl]")

    if rm:
        await DatabaseCache.load_cache()
    return await message.reply(f"**Removed:**\n>{word}")
