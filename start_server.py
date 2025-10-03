#!/usr/bin/env python3
"""
快速啟動伺服器腳本
檢查環境並啟動 YouTube 下載器
"""

import os
import sys
import subprocess
from pathlib import Path
from high_quality_config import check_ffmpeg

def check_dependencies():
    """檢查必要的依賴項"""
    print("🔍 檢查環境...")
    
    # 檢查 Python 版本
    python_version = sys.version_info
    if python_version < (3, 7):
        print("❌ Python 版本過舊！需要 Python 3.7+")
        return False
    print(f"✅ Python {python_version.major}.{python_version.minor}")
    
    # 檢查必要模組
    required_modules = ['flask', 'yt_dlp', 'requests']
    missing_modules = []
    
    for module in required_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} 未安裝")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n📦 安裝缺少的模組...")
        install_cmd = [sys.executable, '-m', 'pip', 'install'] + missing_modules
        try:
            subprocess.run(install_cmd, check=True)
            print("✅ 依賴項安裝完成")
        except subprocess.CalledProcessError:
            print("❌ 依賴項安裝失敗")
            return False
    
    # 檢查 FFmpeg
    if check_ffmpeg():
        print("✅ FFmpeg（可下載高解析度）")
    else:
        print("⚠️ FFmpeg 未安裝（僅可下載 720p 以下）")
        print("   💡 執行 python install_ffmpeg.py 安裝 FFmpeg")
    
    # 檢查目錄結構
    required_dirs = ['downloads', 'templates']
    for directory in required_dirs:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ 目錄 {directory}/")
    
    # 檢查關鍵檔案
    required_files = ['app.py', 'templates/index.html', 'cookies.txt']
    for file_path in required_files:
        if Path(file_path).exists():
            print(f"✅ 檔案 {file_path}")
        else:
            print(f"⚠️ 檔案 {file_path} 不存在")
    
    return True

def main():
    """主函式"""
    print("🎬 YouTube 高解析度下載器")
    print("=" * 40)
    
    # 檢查環境
    if not check_dependencies():
        print("\n❌ 環境檢查失敗！請修復上述問題後重試。")
        input("按 Enter 鍵退出...")
        return False
    
    print("\n🚀 環境檢查完成！啟動伺服器...")
    print("=" * 40)
    
    try:
        # 啟動 Flask 應用
        from app import app
        
        print("📡 伺服器資訊：")
        print("   地址: http://localhost:5000")
        print("   地址: http://127.0.0.1:5000")
        print("\n🔗 在瀏覽器中開啟上述網址開始使用")
        print("🛑 按 Ctrl+C 停止伺服器")
        print("=" * 40)
        
        app.run(host='0.0.0.0', port=5000, debug=False)
        
    except KeyboardInterrupt:
        print("\n\n👋 伺服器已停止")
    except ImportError as e:
        print(f"\n❌ 匯入錯誤：{e}")
        print("💡 請確認所有檔案都在正確位置")
    except Exception as e:
        print(f"\n❌ 啟動失敗：{e}")
        print("💡 請檢查錯誤訊息並修復問題")
        input("按 Enter 鍵退出...")

if __name__ == "__main__":
    main()
