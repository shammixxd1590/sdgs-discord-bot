# 🌱 SDGs 每日資訊 Discord Bot

每天早上 9:00（台灣時間）自動發送 SDGs 相關資訊到 Discord 頻道。

## 功能
- 📰 Yahoo! 新聞 RSS 抓取
- 🔬 ScienceDirect 學術論文 RSS
- 🌍 Google 新聞 RSS
- 📊 熱門 SDGs 社群話題
- ⏰ 每日 09:00 台灣時間自動發送

## 手動指令
在 Discord 頻道輸入：
- `!sdgs` — 立即發送今日報告
- `!ping` — 確認 Bot 是否運作中

## 設定步驟

### 1. 填入 Bot Token
開啟 `bot.py`，找到第 13 行：
```python
DISCORD_TOKEN = "你的_BOT_TOKEN_填在這裡"
```
把引號裡的內容換成你的 Token。

### 2. 部署到 Railway
1. 前往 https://railway.app 註冊（用 GitHub 登入）
2. 點「New Project」→「Deploy from GitHub repo」
3. 上傳這個資料夾的檔案
4. 部署完成後 Bot 會自動上線

### 3. 邀請 Bot 進入伺服器
前往 Discord Developer Portal → OAuth2 → URL Generator
- Scopes: `bot`
- Permissions: `Send Messages`, `Embed Links`, `Read Message History`
複製 URL 貼到瀏覽器，加入你的伺服器。

## 檔案結構
```
sdgs-discord-bot/
├── bot.py            # 主程式
├── requirements.txt  # 套件清單
├── railway.toml      # Railway 部署設定
└── README.md         # 說明文件
```
