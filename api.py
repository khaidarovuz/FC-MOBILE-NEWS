import os
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from aiogram.types import Update

from database.models import (
    init_db, seed_demo_data,
    get_news, get_events, get_redeem_codes,
    get_cards, get_market_items, get_guides,
    get_tournaments, get_users_count,
)

logger = logging.getLogger(__name__)

# Bot va dispatcher lazim bo'ladi — import circular bo'lmasligi uchun lazy
_bot = None
_dp = None


def set_bot_dp(bot, dp):
    global _bot, _dp
    _bot = bot
    _dp = dp


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    seed_demo_data()
    logger.info("FastAPI started, DB ready")
    yield
    logger.info("FastAPI shutting down")


app = FastAPI(
    title="FC Mobile Uzbekistan API",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


# ── Health / Root ──────────────────────────────────────────────────────────

@app.head("/")
@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """UptimeRobot va oddiy GET uchun bosh sahifa."""
    if request.method == "HEAD":
        return HTMLResponse(content="", status_code=200)
    news = get_news(6)
    events = get_events(4)
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "news": news, "events": events},
    )


@app.get("/health")
async def health():
    return {"status": "ok"}


# ── Telegram Webhook ───────────────────────────────────────────────────────

@app.post("/webhook")
async def telegram_webhook(request: Request):
    if _bot is None or _dp is None:
        raise HTTPException(status_code=503, detail="Bot not ready")
    try:
        data = await request.json()
        update = Update(**data)
        await _dp.feed_update(_bot, update)
        return JSONResponse({"ok": True})
    except Exception as e:
        logger.error(f"Webhook error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── Pages ──────────────────────────────────────────────────────────────────

@app.get("/news", response_class=HTMLResponse)
async def news_page(request: Request):
    items = get_news(20)
    return templates.TemplateResponse("news.html", {"request": request, "items": items})


@app.get("/events", response_class=HTMLResponse)
async def events_page(request: Request):
    items = get_events(20)
    return templates.TemplateResponse("events.html", {"request": request, "items": items})


@app.get("/redeem", response_class=HTMLResponse)
async def redeem_page(request: Request):
    items = get_redeem_codes(50)
    return templates.TemplateResponse("redeem.html", {"request": request, "items": items})


@app.get("/cards", response_class=HTMLResponse)
async def cards_page(request: Request):
    items = get_cards(50)
    return templates.TemplateResponse("cards.html", {"request": request, "items": items})


@app.get("/market", response_class=HTMLResponse)
async def market_page(request: Request):
    items = get_market_items(30)
    return templates.TemplateResponse("market.html", {"request": request, "items": items})


@app.get("/guides", response_class=HTMLResponse)
async def guides_page(request: Request):
    items = get_guides(30)
    return templates.TemplateResponse("guides.html", {"request": request, "items": items})


@app.get("/tournaments", response_class=HTMLResponse)
async def tournaments_page(request: Request):
    items = get_tournaments(20)
    return templates.TemplateResponse("tournaments.html", {"request": request, "items": items})


@app.get("/contact", response_class=HTMLResponse)
async def contact_page(request: Request):
    return templates.TemplateResponse("contact.html", {"request": request})


# ── JSON API ───────────────────────────────────────────────────────────────

@app.get("/api/news")
async def api_news(limit: int = 10):
    return get_news(limit)


@app.get("/api/events")
async def api_events(limit: int = 10):
    return get_events(limit)


@app.get("/api/redeem")
async def api_redeem(limit: int = 20):
    return get_redeem_codes(limit)


@app.get("/api/cards")
async def api_cards(limit: int = 20):
    return get_cards(limit)


@app.get("/api/market")
async def api_market(limit: int = 20):
    return get_market_items(limit)


@app.get("/api/guides")
async def api_guides(limit: int = 20):
    return get_guides(limit)


@app.get("/api/tournaments")
async def api_tournaments(limit: int = 10):
    return get_tournaments(limit)


@app.get("/api/stats")
async def api_stats():
    return {
        "users": get_users_count(),
        "news": len(get_news(1000)),
        "events": len(get_events(1000)),
        "codes": len(get_redeem_codes(1000)),
    }
