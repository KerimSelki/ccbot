import discord
import requests
import asyncio
import os

# ── Ortam Değişkenlerinden Ayarları Oku ──────────────────────────────────────
DISCORD_TOKEN      = os.environ["DISCORD_TOKEN"]
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID   = os.environ["TELEGRAM_CHAT_ID"]

# Virgülle ayrılmış kanal ID listesi: "123,456,789"
_raw = os.environ.get("WATCH_CHANNEL_IDS", "")
WATCH_CHANNEL_IDS = [int(x.strip()) for x in _raw.split(",") if x.strip()]

# ── Telegram Gönderici ────────────────────────────────────────────────────────
def telegram_send(text: str):
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    try:
        r = requests.post(url, json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text,
            "parse_mode": "HTML",
        }, timeout=10)
        if r.ok:
            print("✅ Telegram gönderildi")
        else:
            print(f"❌ Telegram hatası: {r.text}")
    except Exception as e:
        print(f"❌ Telegram isteği başarısız: {e}")

# ── Discord İstemcisi ─────────────────────────────────────────────────────────
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f"🤖 Bot aktif: {client.user}")
    print(f"👁  İzlenen kanallar: {WATCH_CHANNEL_IDS or 'Tümü'}")

@client.event
async def on_message(message: discord.Message):
    if message.author == client.user:
        return

    # Kanal filtresi
    if WATCH_CHANNEL_IDS and message.channel.id not in WATCH_CHANNEL_IDS:
        return

    guild   = message.guild.name if message.guild else "DM"
    channel = getattr(message.channel, "name", "—")
    author  = message.author.display_name
    content = message.content or "[Metin dışı içerik]"

    msg = (
        f"🔔 <b>Discord Bildirimi</b>\n"
        f"📌 <b>Sunucu:</b> {guild}\n"
        f"📢 <b>Kanal:</b> #{channel}\n"
        f"👤 <b>Gönderen:</b> {author}\n\n"
        f"{content}"
    )

    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, telegram_send, msg)

client.run(DISCORD_TOKEN)
