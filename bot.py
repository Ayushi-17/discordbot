import discord
from discord.ext import commands, tasks
import os
from dotenv import load_dotenv
from scraper import scrape_events

# ──────────────────── ENV SETUP ────────────────────
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
POSTED_FILE = os.path.join(BASE_DIR, "posted_events.txt")

# ──────────────────── BOT SETUP ────────────────────
intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# ──────────────────── WEEKLY TASK ────────────────────
@tasks.loop(hours=168)  # runs once every 7 days
async def weekly_events():
    channel = bot.get_channel(CHANNEL_ID)
    if not channel:
        return

    # Load already-posted URLs
    try:
        with open(POSTED_FILE, "r") as f:
            posted = set(f.read().splitlines())
    except FileNotFoundError:
        posted = set()

    events = scrape_events()
    new_events = [e for e in events if e["url"] not in posted]

    if not new_events:
        return

    await channel.send("📢 **New Hackathons & Tech Events**\n")

    with open(POSTED_FILE, "a") as f:
        for e in new_events:
            message = (
                f"🚀 **{e['name']}**\n"
                f"🧠 {e['gist']}\n"
                f"⏳ {e['time']}\n"
                f"📍 {e['location']}\n"
                f"🔗 <{e['url']}>\n"

            )
            await channel.send(message)
            f.write(e["url"] + "\n")

# ──────────────────── EVENTS ────────────────────
@bot.event
async def on_ready():
    print(f"✅ Bot is online as {bot.user}")

    if not weekly_events.is_running():
        weekly_events.start()

# ──────────────────── COMMANDS ────────────────────
@bot.command()
async def ping(ctx):
    await ctx.send("🏓 Pong!")

@bot.command()
async def hello(ctx):
    await ctx.send("Hello! 👋")

@bot.command()
async def about(ctx):
    await ctx.send(
        "🤖 **Hackthrough** helps you stay updated with hackathons, conferences, and tech events!"
    )

@bot.command()
async def events(ctx):
    events = scrape_events()

    if not events:
        await ctx.send("😕 No events found right now.")
        return

    message = "📢 **Latest Hackathons & Tech Events**\n\n"

    for e in events:
        message += (
            f"🚀 **{e['name']}**\n"
            f"🧠 {e['gist']}\n"
            f"📅 {e.get('date', 'Dates not announced')}\n"
            f"📍 {e['location']}\n"
            f"🔗 {e['url']}\n\n"
        )

    await ctx.send(message)


@bot.command()
async def testevents(ctx):
    events = scrape_events()
    message = "🧪 **Test Events Fetch**\n\n"

    for e in events:
        message += f"• {e['name']} ({e['location']})\n{e['url']}\n\n"

    await ctx.send(message)

@bot.command()
async def testpost(ctx):
    channel = bot.get_channel(CHANNEL_ID)
    if not channel:
        await ctx.send("❌ Channel not found")
        return
    await channel.send("✅ Scheduled posting works!")

# ──────────────────── RUN BOT ────────────────────
bot.run(TOKEN)
