import os
import asyncio
import logging

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart, Command
from aiogram.types import (
    Message, ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardMarkup, InlineKeyboardButton,
)
from aiogram.fsm.storage.memory import MemoryStorage

from database.models import (
    save_user, get_all_users, get_users_count, is_admin,
    add_admin, remove_admin, get_admins,
    get_news, get_events, get_redeem_codes,
    get_cards, get_market_items, get_guides,
    get_tournaments, add_broadcast,
)

logger = logging.getLogger(__name__)

TOKEN = os.getenv("TOKEN", "")
BASE_URL = os.getenv("BASE_URL", "")
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# ── Keyboards ──────────────────────────────────────────────────────────────

MAIN_MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📰 Yangiliklar"), KeyboardButton(text="🎮 Eventlar")],
        [KeyboardButton(text="🎁 Redeem kodlar"), KeyboardButton(text="👥 Kartalar")],
        [KeyboardButton(text="📈 Market"), KeyboardButton(text="🏆 Turnirlar")],
        [KeyboardButton(text="📚 Qo'llanmalar"), KeyboardButton(text="🌐 Web sayt")],
        [KeyboardButton(text="📞 Aloqa")],
    ],
    resize_keyboard=True,
)

ADMIN_MENU = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📊 Statistika"), KeyboardButton(text="📢 Broadcast")],
        [KeyboardButton(text="👤 Adminlar"), KeyboardButton(text="➕ Admin qo'sh")],
        [KeyboardButton(text="➖ Admin o'chir"), KeyboardButton(text="🔙 Asosiy menyu")],
    ],
    resize_keyboard=True,
)

# ── Helpers ────────────────────────────────────────────────────────────────

def fmt_news(item: dict) -> str:
    return (
        f"📰 <b>{item['title']}</b>\n\n"
        f"{item['content']}\n\n"
        f"🏷 #{item.get('category','general')}  📅 {item['created_at'][:10]}"
    )


def fmt_event(item: dict) -> str:
    dates = ""
    if item.get("start_date"):
        dates = f"\n📅 {item['start_date']} — {item.get('end_date','?')}"
    return f"🎮 <b>{item['title']}</b>\n\n{item['description']}{dates}"


def fmt_code(item: dict) -> str:
    expires = f"\n⏳ Muddat: {item['expires_at']}" if item.get("expires_at") else ""
    return (
        f"🎁 <code>{item['code']}</code>\n"
        f"📝 {item.get('description','')}\n"
        f"🎀 {item.get('reward','')}{expires}"
    )


def fmt_card(item: dict) -> str:
    return (
        f"👥 <b>{item['name']}</b>\n"
        f"⭐ Reyting: {item.get('rating','?')} | 🏃 {item.get('position','?')}\n"
        f"🏷 Tur: {item.get('card_type','?')}\n"
        f"📝 {item.get('description','')}"
    )


def fmt_guide(item: dict) -> str:
    return f"📚 <b>{item['title']}</b>\n\n{item['content']}"


def fmt_tournament(item: dict) -> str:
    status_map = {"active": "🟢 Faol", "upcoming": "🔜 Kelayotgan", "finished": "🔴 Tugagan"}
    status = status_map.get(item.get("status", ""), item.get("status", ""))
    return (
        f"🏆 <b>{item['title']}</b>\n"
        f"{item.get('description','')}\n"
        f"🏅 Sovrin: {item.get('prize','?')}\n"
        f"📅 {item.get('start_date','?')} — {item.get('end_date','?')}\n"
        f"Status: {status}"
    )


async def send_long(message: Message, items: list, formatter, empty_text: str):
    if not items:
        await message.answer(empty_text)
        return
    for item in items[:5]:
        await message.answer(formatter(item), parse_mode="HTML")


# ── Handlers ───────────────────────────────────────────────────────────────

@dp.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    save_user(user.id, user.username or "", user.full_name or "")
    await message.answer(
        f"⚽ <b>FC Mobile Uzbekistan</b> botiga xush kelibsiz, {user.first_name}!\n\n"
        "Quyidagi bo'limlardan birini tanlang:",
        reply_markup=MAIN_MENU,
        parse_mode="HTML",
    )


@dp.message(Command("admin"))
async def cmd_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Sizda admin huquqi yo'q.")
        return
    await message.answer("🔧 Admin paneliga xush kelibsiz!", reply_markup=ADMIN_MENU)


# ── Main menu handlers ─────────────────────────────────────────────────────

@dp.message(F.text == "📰 Yangiliklar")
async def handle_news(message: Message):
    items = get_news(5)
    await send_long(message, items, fmt_news, "📰 Hozircha yangilik yo'q.")


@dp.message(F.text == "🎮 Eventlar")
async def handle_events(message: Message):
    items = get_events(5)
    await send_long(message, items, fmt_event, "🎮 Hozircha aktiv event yo'q.")


@dp.message(F.text == "🎁 Redeem kodlar")
async def handle_redeem(message: Message):
    items = get_redeem_codes(10)
    if not items:
        await message.answer("🎁 Hozircha aktiv redeem kod yo'q.")
        return
    text = "🎁 <b>Faol Redeem kodlar:</b>\n\n"
    for item in items:
        expires = f" (muddat: {item['expires_at']})" if item.get("expires_at") else ""
        text += f"✅ <code>{item['code']}</code> — {item.get('reward','')}{expires}\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(F.text == "👥 Kartalar")
async def handle_cards(message: Message):
    items = get_cards(5)
    await send_long(message, items, fmt_card, "👥 Hozircha karta yo'q.")


@dp.message(F.text == "📈 Market")
async def handle_market(message: Message):
    items = get_market_items(5)
    if not items:
        await message.answer("📈 Market ma'lumotlari hozircha mavjud emas.")
        return
    text = "📈 <b>Market yangiliklari:</b>\n\n"
    for item in items:
        text += f"🔸 <b>{item['title']}</b> — {item.get('price','?')}\n{item.get('description','')}\n\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(F.text == "🏆 Turnirlar")
async def handle_tournaments(message: Message):
    items = get_tournaments(5)
    await send_long(message, items, fmt_tournament, "🏆 Hozircha turnir yo'q.")


@dp.message(F.text == "📚 Qo'llanmalar")
async def handle_guides(message: Message):
    items = get_guides(5)
    await send_long(message, items, fmt_guide, "📚 Hozircha qo'llanma yo'q.")


@dp.message(F.text == "🌐 Web sayt")
async def handle_website(message: Message):
    url = BASE_URL or "https://fcmobile-uz.onrender.com"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🌐 Saytga o'tish", url=url)]
    ])
    await message.answer("🌐 FC Mobile Uzbekistan rasmiy veb-saytiga o'ting:", reply_markup=kb)


@dp.message(F.text == "📞 Aloqa")
async def handle_contact(message: Message):
    await message.answer(
        "📞 <b>Biz bilan bog'laning:</b>\n\n"
        "📧 Email: fcmobile.uz@gmail.com\n"
        "💬 Telegram: @fcmobile_uz\n"
        "🌐 Veb-sayt: fcmobile-uz.onrender.com\n\n"
        "Savol va takliflaringiz uchun murojaat qiling!",
        parse_mode="HTML",
    )


# ── Admin handlers ─────────────────────────────────────────────────────────

@dp.message(F.text == "🔙 Asosiy menyu")
async def back_to_main(message: Message):
    await message.answer("Asosiy menyuga qaytdingiz.", reply_markup=MAIN_MENU)


@dp.message(F.text == "📊 Statistika")
async def admin_stats(message: Message):
    if not is_admin(message.from_user.id):
        return
    count = get_users_count()
    news_c = len(get_news(1000))
    events_c = len(get_events(1000))
    codes_c = len(get_redeem_codes(1000))
    await message.answer(
        f"📊 <b>Bot statistikasi:</b>\n\n"
        f"👤 Foydalanuvchilar: <b>{count}</b>\n"
        f"📰 Yangiliklar: <b>{news_c}</b>\n"
        f"🎮 Eventlar: <b>{events_c}</b>\n"
        f"🎁 Redeem kodlar: <b>{codes_c}</b>",
        parse_mode="HTML",
    )


@dp.message(F.text == "👤 Adminlar")
async def admin_list(message: Message):
    if not is_admin(message.from_user.id):
        return
    admins = get_admins()
    if not admins:
        await message.answer("Admin ro'yxati bo'sh.")
        return
    text = "👤 <b>Adminlar:</b>\n\n"
    for a in admins:
        text += f"• ID: <code>{a['telegram_id']}</code>\n"
    await message.answer(text, parse_mode="HTML")


@dp.message(F.text == "➕ Admin qo'sh")
async def prompt_add_admin(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("➕ Admin qo'shish uchun:\n/addadmin <telegram_id>")


@dp.message(F.text == "➖ Admin o'chir")
async def prompt_remove_admin(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("➖ Admin o'chirish uchun:\n/removeadmin <telegram_id>")


@dp.message(Command("addadmin"))
async def cmd_add_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q.")
        return
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer("Foydalanish: /addadmin <telegram_id>")
        return
    tid = int(parts[1])
    add_admin(tid)
    await message.answer(f"✅ Admin qo'shildi: <code>{tid}</code>", parse_mode="HTML")


@dp.message(Command("removeadmin"))
async def cmd_remove_admin(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q.")
        return
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        await message.answer("Foydalanish: /removeadmin <telegram_id>")
        return
    tid = int(parts[1])
    remove_admin(tid)
    await message.answer(f"✅ Admin o'chirildi: <code>{tid}</code>", parse_mode="HTML")


@dp.message(F.text == "📢 Broadcast")
async def prompt_broadcast(message: Message):
    if not is_admin(message.from_user.id):
        return
    await message.answer("📢 Broadcast yuborish uchun:\n/broadcast <xabar matni>")


@dp.message(Command("broadcast"))
async def cmd_broadcast(message: Message):
    if not is_admin(message.from_user.id):
        await message.answer("❌ Ruxsat yo'q.")
        return
    text = message.text[len("/broadcast"):].strip()
    if not text:
        await message.answer("Foydalanish: /broadcast <xabar>")
        return

    users = get_all_users()
    sent = 0
    failed = 0
    for user in users:
        try:
            await bot.send_message(user["telegram_id"], text, parse_mode="HTML")
            sent += 1
        except Exception:
            failed += 1
        await asyncio.sleep(0.05)

    add_broadcast(text, sent)
    await message.answer(
        f"📢 Broadcast tugadi!\n✅ Yuborildi: {sent}\n❌ Xato: {failed}"
    )


# ── Webhook setup ──────────────────────────────────────────────────────────

async def setup_webhook():
    webhook_path = WEBHOOK_URL or f"{BASE_URL}/webhook"
    if not webhook_path:
        logger.warning("WEBHOOK_URL and BASE_URL not set, skipping webhook setup")
        return
    await bot.set_webhook(webhook_path)
    logger.info(f"Webhook set: {webhook_path}")


async def remove_webhook():
    await bot.delete_webhook()
    logger.info("Webhook removed")


async def run_polling():
    """Local development uchun polling."""
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Starting polling...")
    await dp.start_polling(bot)
