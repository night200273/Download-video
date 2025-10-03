#!/bin/bash
# Install FFmpeg on Render
wget -q https://johnvansickle.com/ffmpeg/releases/ffmpeg-release-amd64-static.tar.xz
tar xf ffmpeg-release-amd64-static.tar.xz
mv ffmpeg-*-amd64-static/ffmpeg /opt/render/project/src/
mv ffmpeg-*-amd64-static/ffprobe /opt/render/project/src/
rm -rf ffmpeg-*
export PATH="/opt/render/project/src:$PATH"
