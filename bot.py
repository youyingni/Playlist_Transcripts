import os
import json
import urllib.request
import urllib.parse
import yt_dlp
import discord
import asyncio
import shutil
import uuid
import time

# ==========================================
# 核心抓取邏輯
# ==========================================
def get_videos_list(url):
    """取得影片清單，並回傳處理類型標籤"""
    parsed = urllib.parse.urlparse(url)
    query = urllib.parse.parse_qs(parsed.query)
    
    video_id = query.get('v', [None])[0]
    list_id = query.get('list', [None])[0]
    
    ydl_opts = {'extract_flat': True, 'quiet': True, 'no_warnings': True}

    # 邏輯 A: 自動合輯 (RD開頭) -> 抓取單曲真實資訊
    if list_id and list_id.startswith('RD'):
        if video_id:
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(f"https://www.youtube.com/watch?v={video_id}", download=False)
                    title = info.get('title') or video_id
                    print(f"🎵 偵測到 Mix，已獲取曲名: {title}")
                    return [(video_id, title)], "🎵 自動合輯 / 單曲"
            except:
                return [(video_id, "單曲")], "🎵 自動合輯 / 單曲"
        return [], "未知類型"

    # 邏輯 B: 播放清單或單影片
    target_url = url
    label = "🎬 單一影片"
    if list_id:
        target_url = f"https://www.youtube.com/playlist?list={list_id}"
        label = "📂 播放清單"

    videos = []
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(target_url, download=False)
            if 'entries' in result:
                for entry in result['entries']:
                    if entry and entry.get('id'):
                        videos.append((entry['id'], entry.get('title') or entry['id']))
            else:
                videos.append((result['id'], result.get('title') or result['id']))
    except Exception as e:
        print(f"⚠️ 讀取網址失敗: {e}")
        
    return videos, label

def extract_transcript(json3_url):
    """解析字幕內容"""
    try:
        req = urllib.request.Request(json3_url, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            data = json.loads(response.read().decode('utf-8'))
        lines = []
        for event in data.get('events', []):
            if 'segs' in event:
                line = "".join([s.get('utf8', '') for s in event['segs']]).strip()
                if line: lines.append(line.replace('\n', ' '))
        return "\n".join(lines)
    except:
        return None

def process_task(url):
    """執行下載與打包任務"""
    session_id = str(uuid.uuid4())[:8]
    output_dir = f"Transcripts_{session_id}"
    os.makedirs(output_dir, exist_ok=True)

    videos, label = get_videos_list(url)
    if not videos:
        return 0, 0, ["找不到影片或私人群組"], None, output_dir, label

    success_list = []
    fail_reasons = []
    ydl_opts = {'skip_download': True, 'quiet': True, 'no_warnings': True}

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for vid, title in videos:
            try:
                info = ydl.extract_info(f"https://www.youtube.com/watch?v={vid}", download=False)
                subs = info.get('subtitles', {})
                auto = info.get('automatic_captions', {})
                
                # 字幕尋找策略
                target_sub = None
                for lang in ['zh-TW', 'zh-Hant', 'zh', 'en']: # 優先序
                    if lang in subs: target_sub = subs[lang]; break
                    if not target_sub:
                        for k in auto.keys():
                            if lang in k: target_sub = auto[k]; break
                
                # 備援：如果指定語言都沒有，抓取第一個可用的字幕
                if not target_sub:
                    all_s = {**subs, **auto}
                    if all_s: target_sub = list(all_s.values())[0]

                json3 = next((f['url'] for f in target_sub if f.get('ext') == 'json3'), None) if target_sub else None
                
                if json3:
                    content = extract_transcript(json3)
                    if content:
                        safe_name = "".join(c for c in title if c.isalnum() or c in " ._-").rstrip()
                        with open(os.path.join(output_dir, f"{safe_name}.txt"), "w", encoding="utf-8") as f:
                            f.write(content)
                        success_list.append(title)
                        continue
                
                fail_reasons.append(f"{title} (原因: 影片完全無字幕)")
            except Exception as e:
                reason = "原因: 請求過多被封鎖" if "429" in str(e) else f"原因: 讀取失敗"
                fail_reasons.append(f"{title} ({reason})")

    zip_path = None
    if success_list:
        zip_name = f"Transcripts_{session_id}"
        shutil.make_archive(zip_name, 'zip', output_dir)
        zip_path = f"{zip_name}.zip"

    return len(success_list), len(fail_reasons), fail_reasons, zip_path, output_dir, label

# ==========================================
# Discord 機器人連線
# ==========================================
intents = discord.Intents.default()
intents.message_content = True 
bot = discord.Client(intents=intents) 

TARGET_CHANNEL_ID = 1485916117573570642

@bot.event
async def on_ready():
    print(f'✅ 2.0 版啟動！機器人 [{bot.user}] 監聽頻道: {TARGET_CHANNEL_ID}')

@bot.event
async def on_message(message):
    if message.author == bot.user or message.channel.id != TARGET_CHANNEL_ID: return

    if 'youtube.com' in message.content or 'youtu.be' in message.content:
        url = next((w for w in message.content.split() if 'http' in w), None)
        if not url: return

        await message.channel.send(f"🚀 **收到連結！** 正在分析影片資訊...")
        
        success, fail, fail_details, zip_file, tmp_dir, label = await asyncio.to_thread(process_task, url)
        
        report = f"📊 **處理結果 ({label})：**\n✅ 成功: {success} 部\n❌ 失敗: {fail} 部"
        if fail > 0:
            report += "\n\n⚠️ **失敗詳情：**\n" + "\n".join([f"- {d}" for d in fail_details[:5]])
        
        await message.channel.send(report)
        
        if zip_file:
            await message.channel.send(f"📦 **打包完成！** 所有逐字稿已按曲名存檔：", file=discord.File(zip_file))
            os.remove(zip_file)
        
        if os.path.exists(tmp_dir): shutil.rmtree(tmp_dir)

# 🚨 請填入你的安全 Token
bot.run('YOUR_BOT_TOKEN_HERE')