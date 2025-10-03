from flask import Flask, request, render_template, jsonify, Response, stream_with_context
import yt_dlp
import re
import os
import shutil
import sys
import io
import json
import time
from high_quality_config import get_high_quality_config, get_recommended_format, check_ffmpeg

# 設定 Windows 終端機的 UTF-8 編碼
if sys.platform == 'win32':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

app = Flask(__name__)

# 全域變數儲存下載進度
download_progress = {
    'status': 'idle',
    'percentage': 0,
    'speed': '',
    'eta': '',
    'downloaded': '',
    'total': '',
    'title': ''
}

@app.route('/')
def index():
    return render_template('index.html')

def progress_hook(d):
    """下載進度回調函數"""
    global download_progress

    if d['status'] == 'downloading':
        download_progress['status'] = 'downloading'
        # 計算下載百分比
        if 'total_bytes' in d:
            download_progress['percentage'] = int(d['downloaded_bytes'] / d['total_bytes'] * 100)
            download_progress['total'] = format_bytes(d['total_bytes'])
        elif 'total_bytes_estimate' in d:
            download_progress['percentage'] = int(d['downloaded_bytes'] / d['total_bytes_estimate'] * 100)
            download_progress['total'] = format_bytes(d['total_bytes_estimate'])

        download_progress['downloaded'] = format_bytes(d['downloaded_bytes'])
        download_progress['speed'] = d.get('_speed_str', 'N/A')
        download_progress['eta'] = d.get('_eta_str', 'N/A')

    elif d['status'] == 'finished':
        download_progress['status'] = 'processing'
        download_progress['percentage'] = 100

def format_bytes(bytes):
    """格式化字節大小"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes < 1024.0:
            return f"{bytes:.1f} {unit}"
        bytes /= 1024.0
    return f"{bytes:.1f} TB"

@app.route('/download', methods=['POST'])
def download():
    global download_progress

    video_url = request.form['video_url']
    quality = request.form.get('quality', '720p')

    # 重置進度
    download_progress = {
        'status': 'starting',
        'percentage': 0,
        'speed': '',
        'eta': '',
        'downloaded': '',
        'total': '',
        'title': ''
    }

    # 驗證 URL 是否為有效的 YouTube 影片鏈接
    if not re.match(r'https?://(www\.)?youtube\.com/watch\?v=|https?://(www\.)?youtu\.be/', video_url):
        return '❌ 請輸入有效的 YouTube 影片網址！'

    # 檢查 FFmpeg（高解析度需要）
    has_ffmpeg = check_ffmpeg()
    if quality in ['4k', '1440p', '1080p'] and not has_ffmpeg:
        return '''
        ⚠️ <strong>高解析度下載需要 FFmpeg！</strong><br><br>
        <strong>Windows 安裝方法：</strong><br>
        1. 下載：<a href="https://ffmpeg.org/download.html" target="_blank">https://ffmpeg.org/download.html</a><br>
        2. 或使用 Chocolatey：<code>choco install ffmpeg</code><br>
        3. 或使用 winget：<code>winget install ffmpeg</code><br><br>
        <strong>替代方案：</strong> 選擇 720p 或更低解析度
        '''

    # 確保 downloads 目錄存在
    os.makedirs('downloads', exist_ok=True)

    # 取得高品質配置
    ydl_opts = get_high_quality_config()

    # 添加進度回調
    ydl_opts['progress_hooks'] = [progress_hook]

    # 設定選擇的品質格式
    ydl_opts['format'] = get_recommended_format(quality)

    # 根據品質調整檔名
    if quality == 'audio':
        ydl_opts['outtmpl'] = 'downloads/%(title)s [Audio].%(ext)s'
    else:
        ydl_opts['outtmpl'] = f'downloads/%(title)s [{quality.upper()}].%(ext)s'

    # 高解析度需要更長的逾時時間
    if quality in ['4k', '1440p']:
        ydl_opts['socket_timeout'] = 60
        ydl_opts['sleep_interval'] = 3
        ydl_opts['max_sleep_interval'] = 10

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # 先獲取影片資訊
            print(f"正在提取影片資訊：{video_url}")
            info = ydl.extract_info(video_url, download=False)
            
            title = info.get('title', 'Unknown')
            duration = info.get('duration', 0)
            uploader = info.get('uploader', 'Unknown')

            # 儲存標題到進度
            download_progress['title'] = title

            # 檢查是否有要求的解析度
            formats = info.get('formats', [])
            available_heights = [f.get('height') for f in formats if f.get('height')]
            max_height = max(available_heights) if available_heights else 0

            quality_map = {'4k': 2160, '1440p': 1440, '1080p': 1080, '720p': 720, '480p': 480}
            requested_height = quality_map.get(quality, 0)

            if quality != 'best' and quality != 'audio' and requested_height > max_height:
                download_progress['status'] = 'error'
                return f'''
                ⚠️ <strong>此影片沒有 {quality} 解析度！</strong><br><br>
                📊 <strong>影片資訊：</strong><br>
                • 標題：{title}<br>
                • 上傳者：{uploader}<br>
                • 最高解析度：{max_height}p<br><br>
                💡 建議選擇較低解析度重新下載
                '''

            print(f"開始下載：{title} ({quality})")

            # 開始下載
            ydl.download([video_url])

            # 下載完成
            download_progress['status'] = 'completed'
            download_progress['percentage'] = 100

            # 格式化時長
            duration_str = f"{duration//60}:{duration%60:02d}" if duration > 0 else "未知"

            return f'''
            ✅ <strong>下載成功！</strong><br><br>
            📹 <strong>影片：</strong>{title}<br>
            👤 <strong>上傳者：</strong>{uploader}<br>
            ⏱️ <strong>時長：</strong>{duration_str}<br>
            🎬 <strong>品質：</strong>{quality.upper()}<br>
            📁 <strong>儲存位置：</strong>downloads/ 資料夾<br><br>
            🎉 享受您的高品質影片！
            '''
            
    except yt_dlp.utils.ExtractorError as e:
        error_msg = str(e)
        if "Sign in to confirm you're not a robot" in error_msg:
            return '''
            🤖 <strong>需要驗證身份！</strong><br><br>
            請嘗試以下解決方案：<br>
            1. 更新 cookies.txt（執行 update_cookies.py）<br>
            2. 使用 VPN 更換 IP<br>
            3. 等待一段時間後再試<br>
            4. 選擇較低解析度
            '''
        elif "Video unavailable" in error_msg:
            return '❌ 影片不可用！可能是私人影片、已刪除或地區限制。'
        else:
            return f'❌ 影片提取失敗：{error_msg}'
            
    except yt_dlp.utils.DownloadError as e:
        return f'❌ 下載失敗：{str(e)}<br>💡 建議：嘗試較低解析度或檢查網路連線'
        
    except Exception as e:
        return f'❌ 未知錯誤：{str(e)}<br>💡 請查看終端機的詳細錯誤訊息'

@app.route('/progress')
def get_progress():
    """獲取下載進度的 API 端點"""
    global download_progress
    return jsonify(download_progress)

@app.route('/check-ffmpeg')
def check_ffmpeg_status():
    """檢查 FFmpeg 狀態的 API 端點"""
    has_ffmpeg = check_ffmpeg()
    return {
        'ffmpeg_available': has_ffmpeg,
        'message': 'FFmpeg 可用！可下載高解析度影片。' if has_ffmpeg else 'FFmpeg 未安裝，建議只下載 720p 以下影片。'
    }

if __name__ == '__main__':
    print("🎬 夜夜高解析視頻下載器啟動中...")
    print(f"FFmpeg 狀態: {'✅ 已安裝' if check_ffmpeg() else '❌ 未安裝'}")
    port = int(os.environ.get('PORT', 5000))
    print(f"伺服器地址: http://localhost:{port}")
    app.run(host='0.0.0.0', port=port, debug=False)
