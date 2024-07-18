from typing import ClassVar

from .mongo_db import MongoDB


class DatabaseCache:
    channels: ClassVar[dict[int, str]] = {}

    database: MongoDB = MongoDB()

    @classmethod
    async def load_channels(cls) -> None:
        if cls.channels:
            return

        channel_info = await cls.database.get_chats()
        for i in channel_info:
            cls.channels[i.chat_id] = i.chat_name

    @classmethod
    async def add_chat(cls, chat_id: int, chat_name: str) -> bool:
        cls.channels[chat_id] = chat_name
        return await cls.database.add_chat(chat_id=chat_id, chat_name=chat_name)

    @classmethod
    async def del_chat(cls, chat_id: int) -> bool:
        cls.channels.pop(chat_id, None)
        return await cls.database.del_chat(chat_id=chat_id)
