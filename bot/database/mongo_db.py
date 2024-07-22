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
        pipeline = [{"$project": {"_id": 1, "chat_name": 1, "blacklist": 1, "whitelist": 1}}]

        cursor = collection.aggregate(pipeline=pipeline)
        return [ChannelModel(**doc) async for doc in cursor]

    async def get_chat(self, chat_id: int) -> ChannelModel | None:
        collection = self.db["Channels"]
        projection = {"_id": 1, "chat_name": 1, "blacklist": 1, "whitelist": 0}

        document = await collection.find_one({"_id": chat_id}, projection)
        return ChannelModel(**document) if document else None

    async def add_chat(self, chat_id: int, chat_name: str) -> bool:
        collection = self.db["Channels"]
        document = {"_id": chat_id, "chat_name": chat_name}
        return (await collection.insert_one(document)).acknowledged

    async def del_chat(self, chat_id: int) -> bool:
        collection = self.db["Channels"]
        document = {"_id": chat_id}
        return (await collection.delete_one(document)).acknowledged

    async def add_bl(self, chat_id: int, word: str) -> bool:
        collection = self.db["Channels"]
        result = await collection.update_one({"_id": chat_id}, {"$addToSet": {"blacklist": word}}, upsert=True)
        return result.acknowledged

    async def remove_bl(self, chat_id: int, word: str) -> bool:
        collection = self.db["Channels"]
        result = await collection.update_one({"_id": chat_id}, {"$pull": {"blacklist": word}}, upsert=True)
        return result.acknowledged

    async def add_wl(self, chat_id: int, word: str) -> bool:
        collection = self.db["Channels"]
        result = await collection.update_one({"_id": chat_id}, {"$addToSet": {"whitelist": word}}, upsert=True)
        return result.acknowledged

    async def remove_wl(self, chat_id: int, word: str) -> bool:
        collection = self.db["Channels"]
        result = await collection.update_one({"_id": chat_id}, {"$pull": {"whitelist": word}}, upsert=True)
        return result.acknowledged
