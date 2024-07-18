from typing import Any

import dns.resolver
from motor.motor_asyncio import AsyncIOMotorClient
from pymongo.errors import ConfigurationError

from bot.config import config

from .models import ChannelModel


class MongoDB:
    def __init__(self, name: str | None = None) -> None:
        try:
            self.client = AsyncIOMotorClient(host=str(config.MONGO_DB_URL))
        except ConfigurationError:
            dns.resolver.default_resolver = dns.resolver.Resolver(configure=False)
            dns.resolver.default_resolver.nameservers = ["8.8.8.8"]
            self.client = AsyncIOMotorClient(host=str(config.MONGO_DB_URL))
        self.db = self.client[name if name else config.MONGO_DB_NAME]

    async def get_chats(self) -> list[ChannelModel]:
        collection = self.db["Channels"]
        pipeline = [{"$project": {"chat_id": 1, "chat_name": 1}}]

        cursor = collection.aggregate(pipeline=pipeline)
        return [ChannelModel(**doc) async for doc in cursor]

    async def get_chat(self, chat_id: int) -> dict[str, Any] | None:
        collection = self.db["Channels"]
        return await collection.find_one({"chat_id": chat_id}, {})

    async def add_chat(self, chat_id: int, chat_name: str) -> bool:
        collection = self.db["Channels"]
        document = {"chat_id": chat_id, "chat_name": chat_name}
        return (await collection.insert_one(document)).acknowledged

    async def del_chat(self, chat_id: int) -> bool:
        collection = self.db["Channels"]
        document = {"chat_id": chat_id}
        return (await collection.delete_one(document)).acknowledged
