import os
import json
import urllib.request
import yt_dlp

def get_playlist_videos(playlist_url):
    """取得播放清單中所有影片的 ID 與標題"""
    ydl_opts = {'extract_flat': True, 'quiet': True}
    videos = []
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        result = ydl.extract_info(playlist_url, download=False)
        if 'entries' in result:
            for entry in result['entries']:
                if entry.get('id') and entry.get('title'):
                    videos.append((entry['id'], entry['title']))
    return videos

def sanitize_filename(filename):
    """清除檔名中不能使用的特殊字元"""
    keepcharacters = (' ', '.', '_', '-')
    return "".join(c for c in filename if c.isalnum() or c in keepcharacters).rstrip()

def extract_transcript_from_json3(json3_url):
    """從 YouTube 原始的 JSON3 格式中提取純文字並去重複"""
    req = urllib.request.Request(json3_url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req) as response:
        data = json.loads(response.read().decode('utf-8'))
        
    text_lines = []
    # 解析 YouTube 的 JSON3 字幕結構
    for event in data.get('events', []):
        if 'segs' in event:
            # 組合每個文字片段
            line = "".join([seg.get('utf8', '') for seg in event['segs']]).strip()
            # 過濾空白行與簡單的去重複邏輯 (YouTube 自動字幕常有重複行)
            if line and line != '\n':
                line = line.replace('\n', ' ')
                if not text_lines or text_lines[-1] != line:
                    text_lines.append(line)
                    
    return "\n".join(text_lines)

def download_transcripts(playlist_url, output_dir="Transcripts"):
    """使用 yt-dlp 引擎下載並清洗字幕"""
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    print("正在讀取播放清單資訊，請稍候...")
    videos = get_playlist_videos(playlist_url)

    if not videos:
        print("找不到影片，請檢查網址。")
        return

    print(f"共找到 {len(videos)} 部影片，開始抓取逐字稿 (使用純 yt-dlp 引擎)...\n")
    
    success_list = []
    fail_list = []

    # 設定 yt-dlp 獲取影片後設資料(含字幕連結)，但不下載影片實體
    ydl_opts = {'skip_download': True, 'quiet': True}

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for video_id, title in videos:
            safe_title = sanitize_filename(title)
            file_path = os.path.join(output_dir, f"{safe_title}_{video_id}.txt")
            print(f"處理中: {title} ...", end=" ", flush=True)
            
            try:
                video_url = f"https://www.youtube.com/watch?v={video_id}"
                info = ydl.extract_info(video_url, download=False)
                
                # 取得手動上傳與自動產生的字幕清單
                subs = info.get('subtitles', {})
                auto_subs = info.get('automatic_captions', {})
                
                target_langs = ['zh-TW', 'zh-Hant', 'zh', 'en']
                sub_formats = None
                selected_lang = None
                
                # 策略 1：優先尋找手動上傳的目標語言
                for lang in target_langs:
                    if lang in subs:
                        sub_formats = subs[lang]
                        selected_lang = lang
                        break
                        
                # 策略 2：如果沒有，尋找自動產生的目標語言
                if not sub_formats:
                    for lang in target_langs:
                        for auto_lang in auto_subs.keys():
                            if lang in auto_lang:
                                sub_formats = auto_subs[auto_lang]
                                selected_lang = f"自動-{auto_lang}"
                                break
                        if sub_formats:
                            break
                            
                # 策略 3：如果連目標語言都沒有，隨便抓第一個可用的自動字幕
                if not sub_formats and auto_subs:
                    selected_lang = f"自動-{list(auto_subs.keys())[0]}"
                    sub_formats = auto_subs[list(auto_subs.keys())[0]]
                    
                if not sub_formats:
                    print("❌ [失敗] 找不到任何字幕軌道")
                    fail_list.append(title)
                    continue
                    
                # 在可用的格式中尋找 json3 格式 (最容易轉成純文字)
                json3_url = None
                for fmt in sub_formats:
                    if fmt.get('ext') == 'json3':
                        json3_url = fmt.get('url')
                        break
                        
                if not json3_url:
                    print("❌ [失敗] 找不到支援的文字格式")
                    fail_list.append(title)
                    continue
                    
                # 下載並轉換字幕
                transcript_text = extract_transcript_from_json3(json3_url)
                
                if transcript_text:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(transcript_text)
                    print(f"✅ [成功] (語言: {selected_lang})")
                    success_list.append(title)
                else:
                    print("❌ [失敗] 抓取到的字幕內容為空")
                    fail_list.append(title)

            except Exception as e:
                print(f"❌ [異常中斷: {type(e).__name__}]")
                fail_list.append(title)

    # ================= 顯示最終統計結果 =================
    print("\n" + "="*50)
    print("🎉 執行完畢！結果統計：")
    print("="*50)
    print(f"🟢 成功抓取: {len(success_list)} 部影片 (已存入 {output_dir} 資料夾)")
    print(f"🔴 失敗抓取: {len(fail_list)} 部影片")
    if fail_list:
        print("\n⚠️ 以下影片失敗：")
        for f in fail_list:
            print(f"   - {f}")
    print("="*50)

if __name__ == "__main__":
    target_url = "https://www.youtube.com/playlist?list=PLl5WgtLRp-DAP7BWNTXhzCYD5cfrYej42"
    download_transcripts(target_url)