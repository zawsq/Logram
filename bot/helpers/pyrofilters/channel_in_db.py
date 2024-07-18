from pyrogram import filters
from pyrogram.client import Client
from pyrogram.types import Message

from bot.database import DatabaseCache


class ChannelInDatabase:
    @staticmethod
    def channel_in_db() -> filters.Filter:
        async def func(_: None, __: Client, message: Message) -> bool:
            return message.chat.id in DatabaseCache.channels

        return filters.create(func, "ChannelInDatabase")
