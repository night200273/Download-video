#!/usr/bin/env python3
"""
高解析度下載專用配置
"""

import os

def get_high_quality_config():
    """取得高解析度下載的 yt-dlp 配置"""
    
    # 確保下載目錄存在
    os.makedirs('downloads', exist_ok=True)
    
    config = {
        # 基本設置
        'outtmpl': 'downloads/%(title)s [%(height)sp].%(ext)s',
        'cookiefile': 'cookies.txt',
        
        # 高品質專用格式選擇
        # 優先選擇有音頻的完整影片，然後選擇最佳視訊+音頻組合
        'format': 'best[height>=1080]/bestvideo[height>=1080]+bestaudio/best',
        
        # 合併設置（需要 FFmpeg）
        'merge_output_format': 'mp4',  # 強制輸出 MP4 格式
        
        # 網路設置
        'socket_timeout': 30,
        'retries': 10,
        'fragment_retries': 10,
        'skip_unavailable_fragments': True,
        'abort_on_unavailable_fragment': False,
        
        # 反檢測設置（高解析度下載更需要）
        'user_agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
        'referer': 'https://www.youtube.com/',
        
        # 延遲設置（避免被限速）
        'sleep_interval': 2,
        'max_sleep_interval': 8,
        'sleep_interval_requests': 1,
        'sleep_interval_subtitles': 1,
        
        # HTTP 標頭
        'http_headers': {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'zh-TW,zh;q=0.8,en-US;q=0.5,en;q=0.3',
            'Accept-Encoding': 'gzip, deflate',
            'DNT': '1',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        },
        
        # 錯誤處理
        'ignoreerrors': False,
        'no_warnings': False,
        
        # 地理限制繞過
        'geo_bypass': True,
        'geo_bypass_country': 'TW',
        
        # 進階設置
        'writesubtitles': False,  # 如需字幕設為 True
        'writeautomaticsub': False,
        'subtitleslangs': ['zh-Hant', 'zh-Hans', 'zh', 'en'],
        
        # 後處理（如果有 FFmpeg）
        'postprocessors': [],
    }
    
    return config

def get_quality_formats():
    """取得不同品質的格式字串"""
    return {
        'best': 'bestvideo+bestaudio/best',
        '4k': 'bestvideo[height<=2160]+bestaudio[ext=m4a]/bestvideo[height<=2160]+bestaudio/best[height<=2160]',
        '1440p': 'bestvideo[height<=1440]+bestaudio[ext=m4a]/bestvideo[height<=1440]+bestaudio/best[height<=1440]',
        '1080p': 'bestvideo[height<=1080]+bestaudio[ext=m4a]/bestvideo[height<=1080]+bestaudio/best[height<=1080]',
        '720p': 'bestvideo[height<=720]+bestaudio[ext=m4a]/bestvideo[height<=720]+bestaudio/best[height<=720]',
        '480p': 'bestvideo[height<=480]+bestaudio[ext=m4a]/bestvideo[height<=480]+bestaudio/best[height<=480]',
        'audio': 'bestaudio[ext=m4a]/bestaudio/best',
    }

def check_ffmpeg():
    """檢查是否安裝了 FFmpeg"""
    import shutil
    return shutil.which('ffmpeg') is not None

def get_recommended_format(quality):
    """根據是否有 FFmpeg 推薦合適的格式"""
    formats = get_quality_formats()

    if not check_ffmpeg():
        # 沒有 FFmpeg，使用簡單格式（無需合併）
        simple_formats = {
            'best': 'best',
            '4k': 'best[height<=2160]',
            '1440p': 'best[height<=1440]',
            '1080p': 'best[height<=1080]',
            '720p': 'best[height<=720]',
            '480p': 'best[height<=480]',
            'audio': 'bestaudio[ext=m4a]/bestaudio/best',
        }
        return simple_formats.get(quality, 'best')

    return formats.get(quality, 'bestvideo+bestaudio/best')

if __name__ == "__main__":
    print("高解析度下載配置測試")
    print(f"FFmpeg 可用: {check_ffmpeg()}")
    print("\n可用格式:")
    for quality, format_str in get_quality_formats().items():
        print(f"  {quality}: {format_str}")
