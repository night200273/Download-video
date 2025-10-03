#!/usr/bin/env python3
"""
FFmpeg 安裝輔助腳本
用於檢測和指導安裝 FFmpeg
"""

import os
import sys
import shutil
import subprocess
import platform
import requests
import zipfile
from pathlib import Path

def check_ffmpeg():
    """檢查 FFmpeg 是否已安裝"""
    return shutil.which('ffmpeg') is not None

def get_platform_info():
    """獲取平台資訊"""
    system = platform.system().lower()
    arch = platform.machine().lower()
    return system, arch

def install_with_winget():
    """使用 winget 安裝 FFmpeg (Windows 10/11)"""
    try:
        print("🔄 正在使用 winget 安裝 FFmpeg...")
        result = subprocess.run(['winget', 'install', 'ffmpeg'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        print("❌ winget 不可用")
        return False

def install_with_chocolatey():
    """使用 Chocolatey 安裝 FFmpeg"""
    try:
        print("🔄 正在使用 Chocolatey 安裝 FFmpeg...")
        result = subprocess.run(['choco', 'install', 'ffmpeg', '-y'], 
                              capture_output=True, text=True)
        return result.returncode == 0
    except FileNotFoundError:
        print("❌ Chocolatey 不可用")
        return False

def download_ffmpeg_windows():
    """下載並安裝 Windows 版本的 FFmpeg"""
    try:
        print("🔄 正在下載 FFmpeg for Windows...")
        
        # FFmpeg Windows 下載連結
        download_url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
        
        # 下載檔案
        response = requests.get(download_url, stream=True)
        if response.status_code != 200:
            print("❌ 下載失敗")
            return False
        
        # 創建臨時目錄
        temp_dir = Path("temp_ffmpeg")
        temp_dir.mkdir(exist_ok=True)
        
        zip_path = temp_dir / "ffmpeg.zip"
        
        # 儲存檔案
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("📦 正在解壓縮...")
        
        # 解壓縮
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(temp_dir)
        
        # 尋找 ffmpeg.exe
        ffmpeg_dirs = list(temp_dir.glob("ffmpeg-*"))
        if not ffmpeg_dirs:
            print("❌ 找不到 FFmpeg 檔案")
            return False
        
        ffmpeg_exe = ffmpeg_dirs[0] / "bin" / "ffmpeg.exe"
        if not ffmpeg_exe.exists():
            print("❌ 找不到 ffmpeg.exe")
            return False
        
        # 移動到系統路徑
        system_path = Path(os.environ.get('SystemRoot', r'C:\Windows')) / 'System32'
        target_path = system_path / 'ffmpeg.exe'
        
        try:
            shutil.copy2(ffmpeg_exe, target_path)
            print(f"✅ FFmpeg 已安裝到 {target_path}")
        except PermissionError:
            # 如果沒有權限，安裝到用戶目錄
            user_path = Path.home() / "ffmpeg"
            user_path.mkdir(exist_ok=True)
            target_path = user_path / "ffmpeg.exe"
            shutil.copy2(ffmpeg_exe, target_path)
            
            print(f"✅ FFmpeg 已安裝到 {target_path}")
            print("⚠️ 請將以下路徑加入到系統 PATH 環境變數：")
            print(f"   {user_path}")
        
        # 清理臨時檔案
        shutil.rmtree(temp_dir)
        return True
        
    except Exception as e:
        print(f"❌ 安裝失敗：{e}")
        return False

def show_manual_instructions():
    """顯示手動安裝說明"""
    system, _ = get_platform_info()
    
    print("\n📖 手動安裝 FFmpeg 說明：")
    print("=" * 50)
    
    if system == 'windows':
        print("🖥️ Windows:")
        print("1. 前往 https://ffmpeg.org/download.html")
        print("2. 下載 Windows builds")
        print("3. 解壓縮到任意資料夾（如 C:\\ffmpeg）")
        print("4. 將 bin 資料夾加入系統 PATH 環境變數")
        print("   - 開啟系統設定 > 進階 > 環境變數")
        print("   - 在 PATH 中加入 C:\\ffmpeg\\bin")
        print("5. 重新啟動命令提示字元")
        
    elif system == 'darwin':  # macOS
        print("🍎 macOS:")
        print("使用 Homebrew：")
        print("   brew install ffmpeg")
        print("\n或使用 MacPorts：")
        print("   sudo port install ffmpeg")
        
    else:  # Linux
        print("🐧 Linux:")
        print("Ubuntu/Debian:")
        print("   sudo apt update && sudo apt install ffmpeg")
        print("\nCentOS/RHEL:")
        print("   sudo yum install ffmpeg")
        print("\nArch Linux:")
        print("   sudo pacman -S ffmpeg")

def main():
    """主函式"""
    print("🎬 FFmpeg 安裝檢查器")
    print("=" * 30)
    
    # 檢查是否已安裝
    if check_ffmpeg():
        print("✅ FFmpeg 已經安裝！")
        
        # 測試 FFmpeg
        try:
            result = subprocess.run(['ffmpeg', '-version'], 
                                  capture_output=True, text=True)
            version_info = result.stdout.split('\n')[0]
            print(f"📊 版本資訊：{version_info}")
        except Exception:
            print("⚠️ FFmpeg 可能安裝不完整")
        
        return True
    
    print("❌ FFmpeg 未安裝")
    print("\n🔧 正在嘗試自動安裝...")
    
    system, _ = get_platform_info()
    
    if system == 'windows':
        # Windows 自動安裝嘗試
        success = False
        
        # 嘗試 winget
        if install_with_winget():
            success = True
        # 嘗試 Chocolatey
        elif install_with_chocolatey():
            success = True
        # 嘗試直接下載
        elif download_ffmpeg_windows():
            success = True
        
        if success:
            print("✅ FFmpeg 安裝完成！")
            print("🔄 請重新啟動程式以使用高解析度下載功能")
            return True
        else:
            print("❌ 自動安裝失敗")
    
    # 顯示手動安裝說明
    show_manual_instructions()
    
    print("\n💡 安裝完成後請執行以下命令測試：")
    print("   ffmpeg -version")
    
    return False

if __name__ == "__main__":
    main()
