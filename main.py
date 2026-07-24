import os
import asyncio
import logging

import uvicorn

# Logging sozlash
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def startup():
    from bot import bot, dp, setup_webhook
    from api import app, set_bot_dp

    # Bot va dispatcher'ni API ga ulash
    set_bot_dp(bot, dp)

    # Webhook sozlash
    use_webhook = bool(os.getenv("WEBHOOK_URL") or os.getenv("BASE_URL"))
    if use_webhook:
        await setup_webhook()
        logger.info("Bot webhook rejimida ishlamoqda")
    else:
        logger.info("WEBHOOK_URL yo'q — polling rejimida ishlaydi (local)")
        asyncio.create_task(run_polling_task())


async def run_polling_task():
    from bot import run_polling
    await run_polling()


def main():
    port = int(os.getenv("PORT", 8000))
    host = "0.0.0.0"

    # Bot ishga tushirish
    loop = asyncio.new_event_loop()
    loop.run_until_complete(startup())

    from api import app

    config = uvicorn.Config(
        app,
        host=host,
        port=port,
        loop="asyncio",
        log_level="info",
    )
    server = uvicorn.Server(config)

    try:
        loop.run_until_complete(server.serve())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Server to'xtatildi")
    finally:
        from bot import remove_webhook
        try:
            loop.run_until_complete(remove_webhook())
        except Exception:
            pass
        loop.close()


if __name__ == "__main__":
    main()
