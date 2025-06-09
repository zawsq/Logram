from typing import ClassVar, TypedDict

from .mongo_db import MongoDB


class ChannelsData(TypedDict):
    chat_name: str
    blacklist: set
    whitelist: set


class DatabaseCache:
    channels: ClassVar[dict[int, ChannelsData]] = {}

    database: MongoDB = MongoDB()

    @classmethod
    async def load_cache(cls) -> None:
        "Simple caching, used to load/re-load database cache."
        channel_info = await cls.database.get_chats()
        
        cls.channels.clear()
        for i in channel_info:
            cls.channels[i.id] = {
                "chat_name": i.chat_name,
                "whitelist": set(i.whitelist),
                "blacklist": set(i.blacklist),
            }
