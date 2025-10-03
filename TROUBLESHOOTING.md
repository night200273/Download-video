# YouTube 下載器故障排除指南

## 常見問題和解決方案

### 🚫 問題1：下載被阻擋或失敗

**可能原因：**
- yt-dlp 版本過舊
- Cookies 過期
- YouTube 更新了反爬蟲機制

**解決方案：**

#### 1. 更新 yt-dlp
```bash
pip install --upgrade yt-dlp
```

#### 2. 更新 Cookies
**方法A：使用腳本自動更新**
```bash
python update_cookies.py
```

**方法B：手動更新**
1. 在瀏覽器中打開 YouTube 並登入
2. 安裝 Chrome 擴充功能：[cookies.txt](https://chrome.google.com/webstore/detail/cookiestxt/njabckikapfpffapmjgojcnbfjonfjfg)
3. 在 YouTube 頁面點擊擴充功能
4. 下載 cookies.txt 並覆蓋專案中的檔案

#### 3. 使用代理（如果 IP 被封）
修改 `app.py`，在 `ydl_opts` 中加入：
```python
'proxy': 'http://proxy-server:port',
# 或使用 SOCKS 代理
'proxy': 'socks5://127.0.0.1:1080',
```

### 🎵 問題2：音訊下載失敗

**解決方案：**
安裝 FFmpeg：
```bash
# Windows (使用 Chocolatey)
choco install ffmpeg

# 或手動下載：https://ffmpeg.org/download.html
```

### 🌍 問題3：地區限制影片

**解決方案：**
在 `ydl_opts` 中已包含地區繞過設置：
```python
'geo_bypass': True,
'geo_bypass_country': 'TW',  # 可改為其他國家代碼
```

### ⚠️ 問題4：特定影片格式問題

**解決方案：**
修改格式選擇：
```python
# 只下載音頻
'format': 'bestaudio/best',

# 特定解析度
'format': 'best[height<=480]/best',

# 避免 VP9 格式
'format': 'best[vcodec!=vp9]/best',
```

### 🔧 進階設置

#### 增加下載穩定性
```python
ydl_opts.update({
    'retries': 10,
    'fragment_retries': 10,
    'skip_unavailable_fragments': True,
    'abort_on_unavailable_fragment': False,
})
```

#### 增加延遲避免檢測
```python
ydl_opts.update({
    'sleep_interval': 2,
    'max_sleep_interval': 10,
    'sleep_interval_requests': 1,
})
```

## 🆘 如果以上都無效

1. **檢查 yt-dlp GitHub** 是否有最新的解決方案：
   https://github.com/yt-dlp/yt-dlp

2. **更換下載引擎：**
   - 嘗試使用 `youtube-dl` 而非 `yt-dlp`
   - 或使用線上下載服務

3. **使用 VPN 或代理服務：**
   - 更換 IP 地址可能解決封鎖問題

4. **等待更新：**
   - YouTube 更新反爬蟲機制後，通常幾天內就會有新的解決方案

## 📞 獲取幫助

如果問題持續存在：
- 檢查 yt-dlp 的 GitHub Issues
- 在相關論壇尋求幫助
- 考慮使用替代工具
