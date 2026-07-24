# ⚽ FC Mobile Uzbekistan

FC Mobile UZ uchun professional Telegram bot + Web sayt.

**Stack:** Python 3.13 · aiogram 3.x · FastAPI · SQLite · Jinja2

---

## 📁 Fayl strukturasi

```
fcmobile/
├── main.py              # Kirish nuqtasi
├── api.py               # FastAPI — sahifalar, webhook, API
├── bot.py               # Telegram bot handlerlari
├── database/
│   ├── __init__.py
│   └── models.py        # SQLite CRUD
├── templates/           # Jinja2 HTML shablonlar
│   ├── base.html
│   ├── index.html
│   ├── news.html
│   ├── events.html
│   ├── redeem.html
│   ├── cards.html
│   ├── market.html
│   ├── guides.html
│   ├── tournaments.html
│   └── contact.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── requirements.txt
├── Procfile
├── runtime.txt
├── render.yaml
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚙️ Environment Variables

`.env.example` faylini ko'chirib `.env` yarating:

```bash
cp .env.example .env
```

| Variable | Tavsif |
|----------|--------|
| `TOKEN` | Telegram bot tokeni (@BotFather) |
| `ADMIN_IDS` | Admin Telegram ID lari (vergul bilan: `123,456`) |
| `DATABASE_URL` | SQLite fayl nomi (`fcmobile.db`) |
| `WEBHOOK_URL` | To'liq webhook URL (`https://app.onrender.com/webhook`) |
| `BASE_URL` | Sayt manzili (`https://app.onrender.com`) |
| `PORT` | Server porti (Render avtomatik beradi) |

---

## 🖥 Lokal o'rnatish

```bash
# 1. Repo ni clone qiling
git clone https://github.com/username/fcmobile-uz.git
cd fcmobile-uz

# 2. Virtual muhit yarating
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Kutubxonalarni o'rnating
pip install -r requirements.txt

# 4. .env faylini to'ldiring
cp .env.example .env
# .env ni tahrirlang — TOKEN va ADMIN_IDS ni kiriting

# 5. Ishga tushiring (polling rejimida)
python main.py
```

> **Eslatma:** WEBHOOK_URL va BASE_URL bo'sh bo'lsa, bot polling rejimida ishlaydi.

---

## 🚀 Render Deploy

### 1. GitHub ga push qiling

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/username/fcmobile-uz.git
git push -u origin main
```

### 2. Render'da yangi servis yarating

1. [render.com](https://render.com) ga kiring
2. **New → Web Service** bosing
3. GitHub repo ni ulang
4. Sozlamalar:
   - **Runtime:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `python main.py`

### 3. Environment Variables kiriting

Render dashboard → **Environment** bo'limiga:

```
TOKEN          = your_bot_token
ADMIN_IDS      = your_telegram_id
DATABASE_URL   = fcmobile.db
BASE_URL       = https://your-app.onrender.com
WEBHOOK_URL    = https://your-app.onrender.com/webhook
```

### 4. Deploy tugagach

Bot webhook avtomatik o'rnatiladi. Sayt ishlaydi!

---

## 🤖 Bot buyruqlari

| Buyruq | Tavsif |
|--------|--------|
| `/start` | Botni ishga tushirish |
| `/admin` | Admin panelga kirish |
| `/broadcast <xabar>` | Hammaga xabar yuborish |
| `/addadmin <id>` | Yangi admin qo'shish |
| `/removeadmin <id>` | Adminni o'chirish |

---

## 🔔 UptimeRobot sozlash

Bot 24/7 ishlashi uchun:

1. [uptimerobot.com](https://uptimerobot.com) ga kiring
2. **Add New Monitor** bosing
3. Sozlamalar:
   - **Monitor Type:** HTTP(s)
   - **Friendly Name:** FC Mobile UZ
   - **URL:** `https://your-app.onrender.com/health`
   - **Monitoring Interval:** 5 minutes

Health endpoint har doim `{"status": "ok"}` qaytaradi.

---

## 🌐 API Endpointlar

| Endpoint | Tavsif |
|----------|--------|
| `GET /` | Bosh sahifa |
| `HEAD /` | UptimeRobot ping |
| `GET /health` | `{"status":"ok"}` |
| `POST /webhook` | Telegram webhook |
| `GET /api/news` | Yangiliklar JSON |
| `GET /api/events` | Eventlar JSON |
| `GET /api/redeem` | Redeem kodlar JSON |
| `GET /api/cards` | Kartalar JSON |
| `GET /api/stats` | Statistika JSON |

---

## 📝 Litsenziya

MIT © 2025 FC Mobile Uzbekistan
