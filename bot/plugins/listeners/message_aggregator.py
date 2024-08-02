from typing import cast

from pyrogram.client import Client
from pyrogram.errors import MediaCaptionTooLong, MessageNotModified
from pyrogram.types import Message

from bot.config import config
from bot.database import DatabaseCache
from bot.helpers.pyrofilters import PyroFilters


class LimitedDict(dict):
    def __init__(self, max_size: int) -> None:
        super().__init__()
        self.max_size = max_size

    def __setitem__(self, key: str | int, value: str | int) -> None:
        if len(self) >= self.max_size and key not in self:
            oldest_key = next(iter(self))
            del self[oldest_key]
        super().__setitem__(key, value)


channel_messages: dict[int, dict[int, int]] = LimitedDict(1000)


@Client.on_message(PyroFilters.channel_in_db())
async def message_duplicator(client: Client, message: Message) -> Message | None:
    message_context = message.text or message.caption

    if message_context:
        blacklist = DatabaseCache.channels[message.chat.id]["blacklist"]
        whitelist = DatabaseCache.channels[message.chat.id]["whitelist"]

        message_words = set(message_context.split())

        blacklist_intersection = message_words & blacklist
        whitelist_intersection = message_words & whitelist

        if whitelist and not whitelist_intersection:
            return None
        if blacklist_intersection:
            return None

    reply_to: int | None = None
    if message.chat.id in channel_messages and message.reply_to_message_id:
        reply_to = channel_messages.get(message.chat.id, {}).get(message.reply_to_message_id)

    try:
        copy_message = cast(Message, await message.copy(chat_id=config.MARKET_FEED, reply_to_message_id=reply_to))  # pyright: ignore[reportArgumentType]
    except MediaCaptionTooLong:
        copy_message = cast(Message, await message.forward(chat_id=config.MARKET_FEED, hide_sender_name=True))
    except ValueError:
        # send value error to pyrogerm
        return await client.send_message(chat_id=-1001677343519, text=f"{message.chat.id}: {message.id}")

    channel_messages.setdefault(message.chat.id, {})[message.id] = copy_message.id if copy_message else None

    return copy_message


@Client.on_edited_message(PyroFilters.channel_in_db())
async def message_editor(client: Client, message: Message) -> Message | None:
    to_edit = channel_messages.get(message.chat.id, {}).get(message.id)
    text = message.text or message.caption or ""
    if to_edit:
        try:
            return await client.edit_message_text(
                chat_id=config.MARKET_FEED,
                message_id=to_edit,
                text=text.markdown if text else text,
                disable_web_page_preview=True,
            )
        except MessageNotModified:
            return None
    return None


@Client.on_deleted_messages(PyroFilters.channel_in_db())
async def message_deleter(client: Client, messages: list[Message]) -> int | None:
    messages_to_delete = []
    for message in messages:
        to_delete = channel_messages.get(message.chat.id, {}).get(message.id)
        if to_delete:
            messages_to_delete.append(to_delete)

    if messages_to_delete:
        return await client.delete_messages(chat_id=config.MARKET_FEED, message_ids=messages_to_delete)

    return None
