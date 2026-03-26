# YouTube 字幕下載與打包機器人 (YouTube Playlist Transcripts Bot) 📝🎥

![Python Version](https://img.shields.io/badge/python-%3E%3D3.9-blue)
![yt-dlp](https://img.shields.io/badge/yt--dlp-supported-brightgreen)
![Discord.py](https://img.shields.io/badge/discord.py-ready-purple)
![License](https://img.shields.io/badge/license-MIT-orange)

**YouTube 字幕下載與打包機器人** 是一個基於 Python 與 `yt-dlp` 開發的實用工具集。專門用來快速、大量地擷取 YouTube 單一影片或整份「播放清單」的隱藏字幕（CC），並將其轉換為乾淨的純文字檔（`.txt`）。

專案包含兩種運行模式：你可以選擇作為**本地端腳本**大量下載字幕，或是啟動 **Discord 機器人**，讓群組成員只要貼上 YouTube 網址，機器人就會自動爬取並將所有字幕打包成 `.zip` 檔回傳到頻道中！

---

## 目錄 (Table of Contents)
- [核心功能 (Features)](#核心功能-features)
- [安裝指南 (Installation)](#安裝指南-installation)
- [使用方式 (Usage)](#使用方式-usage)
- [授權條款 (License)](#授權條款-license)
- [貢獻指南 (Contributing)](#貢獻指南-contributing)
- [聯絡方式與致謝 (Contact \& Credits)](#聯絡方式與致謝-contact--credits)

---

## 核心功能 (Features)

* 📚 **支援播放清單解析**：貼上 YouTube 播放清單網址，程式會自動遍歷並抓取清單內所有影片的字幕。
* 🧠 **智慧語言策略**：優先嘗試抓取「繁體中文」與「英文」字幕，若無手動上傳的字幕，會自動退而求其次抓取 YouTube 的「自動產生字幕（Auto-generated）」。
* 🧹 **純文字清洗與去重**：自動解析 YouTube 原始的 `json3` 格式，過濾掉時間軸、程式碼，並自動去除常見的重複行（特別是自動產生的字幕）。
* 🤖 **Discord 機器人整合**：提供 `bot.py`，成員在群組貼網址就能收到機器人的打包回覆（`.zip` 字幕壓縮檔）。
* 🔒 **安全且輕量**：使用純網路請求與 `yt-dlp` 解析中介資料，**不直接下載影片實體檔案**，大幅節省硬碟空間與網路頻寬。

---

## 安裝指南 (Installation)

### 系統環境要求
- **Python**: `3.9` 或以上版本。
- 建議使用虛擬環境 (Virtual Environment) 進行安裝，以避免套件衝突。

### 步驟說明

1. **Clone 專案 / 取得原始碼**：
    將此專案目錄（`Playlist_Transcripts`）放置於您的工作區。

2. **建立並啟用虛擬環境 (可選但建議)**：
    ```bash
    # 建立虛擬環境
    python -m venv .venv

    # 啟用虛擬環境 (Windows)
    .venv\Scripts\activate
    
    # 啟用虛擬環境 (Mac/Linux)
    source .venv/bin/activate
    ```

3. **安裝相依套件庫**：
    請在終端機中透過 `pip` 安裝必要的依賴套件：
    ```bash
    pip install yt-dlp discord.py asyncio
    ```

---

## 使用方式 (Usage)

本專案提供兩種主要的使用方式，請依照您的需求選擇執行：

### 模式一：本地端腳本下載 (`download_playlist.py`)
適合個人想要在自己電腦上大量下載某個播放清單的字幕。
1. 打開 `download_playlist.py`，滑到最下面找到 `target_url` 變數。
2. 將 `target_url` 改成您想要下載的 YouTube 播放清單網址。
3. 執行指令：
   ```bash
   python download_playlist.py
   ```
4. 最終所有 `.txt` 字幕檔都會被儲存在生成的 `Transcripts` 資料夾中。

### 模式二：Discord 機器人服務 (`bot.py`)
適合架設在伺服器上，服務您的 Discord 社群。
1. 開啟 `bot.py`。
2. 將最下方的 `bot.run('您的_TOKEN')` 填入您申請的 Discord Bot Token。
3. 將 `TARGET_CHANNEL_ID` 的變數改成您希望機器人監聽的指定文字頻道 ID。
4. 執行指令：
   ```bash
   python bot.py
   ```
5. 在 Discord 頻道內貼上包含 `youtube.com` 或 `youtu.be` 的網址，機器人便會開始工作，最後附上分析報告與 `.zip` 下載包。

---

## 授權條款 (License)

本專案採用 **MIT License** 授權條款發佈。您可自由下載、修改並在商業與非商業環境下使用，但請保留原著版權與授權聲明。

---

## 貢獻指南 (Contributing)

我們非常歡迎任何形式的貢獻（包含抓蟲、效能優化、增加多語系支援等）！如果您想參與這個開源專案，請按照以下流程：

1. 點擊右上角的 **Fork** 將專案複製到個人帳號。
2. 將自己的 Fork 版本 clone 至本地端 (`git clone https://github.com/YourUsername/Repository-Name.git`)。
3. 建立一個新功能分支 (`git checkout -b feature/AmazingFeature`)。
4. 進行修改並 Commit (`git commit -m 'Add some AmazingFeature'`)。
5. 推送分支 (`git push origin feature/AmazingFeature`)。
6. 回到 GitHub 原專案並發起一則 **Pull Request (PR)**。我們會盡快進行 Review！

---

## 聯絡方式與致謝 (Contact & Credits)

- **專案發起人 / 維護者**：感謝您關注或使用這個 YouTube 字幕工具。如有問題歡迎聯絡yuyingni930518@gmail.com回報。
- **核心庫致謝**：
  - 首要感謝 [yt-dlp](https://github.com/yt-dlp/yt-dlp) 專案提供強大且持續更新的 YouTube 影片/播放清單解析能力。
  - 感謝 [discord.py](https://discordpy.readthedocs.io/) 提供穩定、直覺的 Python Discord API 封裝。
