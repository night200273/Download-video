#!/usr/bin/env python3
"""
更新 YouTube cookies 的腳本
使用方法：python update_cookies.py
"""

import yt_dlp
import os

def update_cookies():
    """更新 cookies.txt 檔案"""
    print("正在更新 YouTube cookies...")
    
    # 使用 yt-dlp 內建的 cookie 擷取功能
    ydl_opts = {
        'cookiefile': 'cookies.txt',
        'cookiesfrombrowser': ('chrome',),  # 從 Chrome 瀏覽器擷取 cookies
        'writeinfojson': False,
        'skip_download': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # 測試用的 YouTube 網址
            test_url = 'https://www.youtube.com/watch?v=dQw4w9WgXcQ'
            ydl.extract_info(test_url, download=False)
            
        print("✅ Cookies 更新成功！")
        return True
        
    except Exception as e:
        print(f"❌ Cookies 更新失敗：{str(e)}")
        print("\n📝 手動解決方案：")
        print("1. 打開瀏覽器，登入 YouTube")
        print("2. 安裝瀏覽器擴充功能 'cookies.txt'")
        print("3. 在 YouTube 頁面點擊擴充功能，下載 cookies.txt")
        print("4. 將下載的 cookies.txt 覆蓋專案中的檔案")
        return False

if __name__ == "__main__":
    update_cookies()
