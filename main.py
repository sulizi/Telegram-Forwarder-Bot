import asyncio
import logging
import os
import signal
import sys

from source.core.Bot import Bot
from source.utils.Console import Terminal
from source.utils.Constants import SESSION_FOLDER_PATH, RESOURCE_FILE_PATH, MEDIA_FOLDER_PATH

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

console = Terminal.console


async def shutdown(loop, signal=None):
    """
    Gracefully shuts down the application by cancelling all pending tasks.

    Args:
        loop (asyncio.AbstractEventLoop): The asyncio event loop.
        signal (signal.Signals, optional): The signal that triggered the shutdown. Defaults to None.
    """
    if signal:
        logging.info(f"Received exit signal {signal.name}...")
    tasks = [t for t in asyncio.all_tasks() if t is not asyncio.current_task()]

    logging.info(f"Cancelling {len(tasks)} tasks...")
    [task.cancel() for task in tasks]

    await asyncio.gather(*tasks, return_exceptions=True)
    loop.stop()


def main():
    """
    Main entry point for the application.

    Initializes required directories, sets up signal handlers for graceful shutdown,
    and starts the Telegram bot.
    """
    os.makedirs(RESOURCE_FILE_PATH, exist_ok=True)
    os.makedirs(MEDIA_FOLDER_PATH, exist_ok=True)
    os.makedirs(SESSION_FOLDER_PATH, exist_ok=True)
    bot = Bot()
    try:
        loop = asyncio.get_event_loop()
        if sys.platform != 'win32':
            signals = (signal.SIGINT, signal.SIGTERM)
            for s in signals:
                loop.add_signal_handler(s, lambda a=s: asyncio.create_task(shutdown(loop, signal=s)))
        loop.run_until_complete(bot.start())
    except Exception as e:
        console.print(f"[bold red]Error:[/bold red] {e}")
    finally:
        loop.close()


if __name__ == "__main__":
    main()
