import asyncio
import logging

from pyrogram.client import Client
from pyrogram.sync import idle
from rich.logging import RichHandler
from rich.traceback import install

from bot.config import config
from bot.database import DatabaseCache
from bot.utils.http_server import HTTPServer

install(show_locals=True)

logging.basicConfig(
    level="INFO",
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler()],
)

background_tasks = set()


async def main() -> None:
    task = None
    if config.HTTP_SERVER:
        http_server = HTTPServer(host=config.HOSTNAME, port=config.PORT)
        task = asyncio.create_task(http_server.run_server())
        background_tasks.add(task)

    user_client = Client(
        name="-",
        session_string=config.SESSION_STRING,
        api_id=config.API_ID,
        api_hash=config.API_HASH,
        skip_updates=False,
        in_memory=True,
        workers=50,
        max_message_cache_size=200,
        plugins={"root": f"{__package__}/plugins" if __package__ else "plugins"},
    )

    await DatabaseCache.load_cache()
    await user_client.start()

    await idle()
    await user_client.stop()

    if task:
        task.add_done_callback(background_tasks.discard)


asyncio.run(main())
