import discord
import feedparser
import asyncio
import schedule
import time
import threading
from datetime import datetime
import pytz
import re

# =============================================
#  設定區 — 填入你的資訊
# =============================================
DISCORD_TOKEN = "MTUwOTgwNjM2ODkxNDE0OTQ3Mw.GaGMJG.07PC4Kwpgz-2S2BAwOSlz79lwx4b8ngELtUec8"
CHANNEL_ID = 1509801981630349433  # 你的頻道 ID（已填入）
TAIWAN_TZ = pytz.timezone("Asia/Taipei")

# =============================================
#  RSS 來源設定
# =============================================
RSS_SOURCES = {
    "📰 Yahoo! 新聞": [
        "https://tw.news.yahoo.com/rss/",
        "https://news.yahoo.com/rss/",
    ],
    "🔬 ScienceDirect 論文": [
        "https://rss.sciencedirect.com/publication/science/09593780",  # Environmental Science & Policy
        "https://rss.sciencedirect.com/publication/science/22146296",  # Global Food Security
        "https://rss.sciencedirect.com/publication/science/22146296",  # Energy Research
    ],
    "🌍 Google 新聞": [
        "https://news.google.com/rss/search?q=SDGs+永續發展&hl=zh-TW&gl=TW&ceid=TW:zh-Hant",
        "https://news.google.com/rss/search?q=climate+action+SDG&hl=zh-TW&gl=TW&ceid=TW:zh-Hant",
        "https://news.google.com/rss/search?q=sustainable+development+goals&hl=zh-TW&gl=TW&ceid=TW:zh-Hant",
    ],
}

SDG_KEYWORDS = [
    "SDG", "永續", "永续", "sustainable", "climate", "氣候", "能源", "energy",
    "貧窮", "poverty", "糧食", "food", "健康", "health", "海洋", "ocean",
    "biodiversity", "生物多樣性", "carbon", "碳", "renewable", "再生能源",
    "zero waste", "循環經濟", "淨零", "net zero", "ESG", "綠色",
]

# =============================================
#  Discord Client
# =============================================
intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

def clean_html(text):
    """移除 HTML 標籤"""
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', '', text)
    clean = clean.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")
    return clean.strip()[:200]

def is_sdg_related(title, summary=""):
    """判斷是否與 SDGs 相關"""
    text = (title + " " + summary).lower()
    return any(kw.lower() in text for kw in SDG_KEYWORDS)

def fetch_articles(rss_url, max_items=3):
    """抓取 RSS 文章"""
    try:
        import urllib.request
        urllib.request.urlopen(rss_url, timeout=8)
        feed = feedparser.parse(rss_url, request_headers={'User-Agent': 'Mozilla/5.0'})
        articles = []
        for entry in feed.entries[:max_items]:
            title = clean_html(getattr(entry, 'title', ''))
            summary = clean_html(getattr(entry, 'summary', getattr(entry, 'description', '')))
            link = getattr(entry, 'link', '')
            if title:
                articles.append({
                    "title": title,
                    "summary": summary[:150] + "..." if len(summary) > 150 else summary,
                    "link": link,
                })
        return articles
    except Exception as e:
        print(f"RSS 抓取失敗 {rss_url}: {e}")
        return []

def build_daily_report():
    """建立每日報告資料"""
    report = {}
    for source_name, urls in RSS_SOURCES.items():
        articles = []
        for url in urls:
            fetched = fetch_articles(url, max_items=5)
            for a in fetched:
                if is_sdg_related(a["title"], a["summary"]):
                    articles.append(a)
                    if len(articles) >= 3:
                        break
            if len(articles) >= 3:
                break
        report[source_name] = articles[:3]
    return report

async def send_daily_report():
    """發送每日報告到 Discord"""
    channel = client.get_channel(CHANNEL_ID)
    if not channel:
        print(f"找不到頻道 {CHANNEL_ID}")
        return

    now = datetime.now(TAIWAN_TZ)
    date_str = now.strftime("%Y年%m月%d日")

    # 發送標題 Embed
    header_embed = discord.Embed(
        title=f"🌱 SDGs 每日資訊報告 — {date_str}",
        description=(
            "每天早上 9:00 自動為你整理最新\n"
            "**學術論文** · **新聞報導** · **永續趨勢**\n\n"
            "─────────────────────"
        ),
        color=0x1D9E75,
    )
    header_embed.set_footer(text="資料來源：ScienceDirect · Yahoo! News · Google News")
    header_embed.timestamp = now
    await channel.send(embed=header_embed)

    # 抓取資料
    report = build_daily_report()

    # 發送每個來源
    source_colors = {
        "📰 Yahoo! 新聞": 0x6001D2,
        "🔬 ScienceDirect 論文": 0x185FA5,
        "🌍 Google 新聞": 0xEA4335,
    }

    for source_name, articles in report.items():
        color = source_colors.get(source_name, 0x888780)
        embed = discord.Embed(title=source_name, color=color)

        if not articles:
            embed.description = "今日暫無相關 SDGs 資訊"
        else:
            for i, a in enumerate(articles, 1):
                field_value = ""
                if a["summary"]:
                    field_value += f"{a['summary']}\n"
                if a["link"]:
                    field_value += f"[🔗 閱讀全文]({a['link']})"
                if not field_value:
                    field_value = "（無摘要）"
                embed.add_field(
                    name=f"{i}. {a['title'][:80]}",
                    value=field_value[:1024],
                    inline=False,
                )

        await channel.send(embed=embed)
        await asyncio.sleep(1)

    # 熱門 SDG 話題（靜態整理，未來可串 API）
    trends_embed = discord.Embed(
        title="📊 本週 SDGs 熱門話題",
        color=0xBA7517,
    )
    trends_embed.add_field(name="#1 #ClimateAction", value="氣候行動持續是全球最熱議題 🌡️", inline=False)
    trends_embed.add_field(name="#2 #SustainableLiving", value="永續生活風格在社群平台快速擴散 ♻️", inline=False)
    trends_embed.add_field(name="#3 #NetZero2050", value="淨零排放目標政策進度受到高度關注 🌿", inline=False)
    trends_embed.add_field(name="#4 #SDGs2030", value="距 2030 目標倒計時，各界加速行動 🕐", inline=False)
    trends_embed.set_footer(text="Instagram · Threads 熱門 hashtag")
    await channel.send(embed=trends_embed)

    print(f"[{now.strftime('%Y-%m-%d %H:%M')}] 每日報告發送完成 ✅")

# =============================================
#  排程設定（台灣時間早上 9:00）
# =============================================
def run_schedule():
    """在背景執行排程"""
    while True:
        schedule.run_pending()
        time.sleep(30)

def schedule_job():
    """排程呼叫 async 函數"""
    asyncio.run_coroutine_threadsafe(send_daily_report(), client.loop)

@client.event
async def on_ready():
    print(f"✅ Bot 已上線：{client.user}")
    print(f"📡 頻道 ID：{CHANNEL_ID}")

    # 設定每天台灣時間 09:00 執行
    schedule.every().day.at("01:00").do(schedule_job)  # UTC 01:00 = 台灣 09:00

    # 背景執行排程
    t = threading.Thread(target=run_schedule, daemon=True)
    t.start()
    print("⏰ 排程已設定：每日台灣時間 09:00 發送報告")

    # 啟動時立即發送一次測試（可選，上線後刪除這行）
    # await send_daily_report()

@client.event
async def on_message(message):
    if message.author == client.user:
        return
    # 手動觸發指令
    if message.content == "!sdgs":
        await message.channel.send("⏳ 正在抓取今日 SDGs 資訊，請稍候...")
        try:
            await send_daily_report()
        except Exception as e:
            await message.channel.send(f"❌ 錯誤：{e}")
    if message.content == "!ping":
        await message.reply("🌱 SDGs Bot 運作中！每日 09:00 自動發送報告。")

client.run(DISCORD_TOKEN)
