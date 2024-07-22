import re

import yaml
from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.config import config
from bot.database import DatabaseCache


@Client.on_message(filters.user(config.ADMIN) & filters.command("get_chats"))
async def add_chat(_: Client, message: Message) -> Message:
    """Add a channel to database.

    Usage: /get_chats
    """

    channels_data = DatabaseCache.channels

    yaml.add_representer(set, lambda dumper, data: dumper.represent_sequence("!set", data))

    yaml_data = yaml.dump(channels_data, sort_keys=False, default_flow_style=False, allow_unicode=True, indent=4)
    yaml_data = re.sub(r"^(-\d+):$\n", r">`\1`:\n", yaml_data, flags=re.MULTILINE)

    return await message.reply(f"**Channel datas:**\n{yaml_data}")
