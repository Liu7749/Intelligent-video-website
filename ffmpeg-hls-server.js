const { spawn } = require('child_process');
const express = require('express');
const path = require('path');
const fs = require('fs');

const app = express();
const mediaPath = path.join(__dirname, 'media', 'live', 'stream');

// 确保目录存在
if (!fs.existsSync(mediaPath)) {
  fs.mkdirSync(mediaPath, { recursive: true });
}

// 提供 HLS 文件访问
app.use('/live/stream', express.static(mediaPath));

// 健康检查
app.get('/health', (req, res) => {
  res.json({ status: 'ok' });
});

app.listen(8888, () => {
  console.log('✓ HTTP 服务器运行在 http://localhost:8888');
  console.log('✓ HLS 流地址: http://localhost:8888/live/stream/index.m3u8');
});

// 启动 FFmpeg RTMP 到 HLS 转码
function startFFmpegTranscoding() {
  console.log('启动 FFmpeg RTMP → HLS 转码...');
  
  const ffmpegPath = 'C:\\ProgramData\\chocolatey\\bin\\ffmpeg.exe';
  const inputUrl = 'rtmp://localhost:1935/live/stream';
  const outputPattern = path.join(mediaPath, 'index.m3u8');
  
  const ffmpegArgs = [
    '-rtbufsize', '100M',        // 增加输入缓冲区
    '-i', inputUrl,              // RTMP 输入
    '-c:v', 'copy',              // 不重新编码视频（更快）
    '-c:a', 'aac',               // 音频编码器
    '-b:a', '128k',              // 音频比特率
    '-f', 'hls',                 // HLS 输出格式
    '-hls_time', '2',            // 每个分段 2 秒
    '-hls_list_size', '5',       // 保留 5 个分段
    '-hls_flags', 'delete_segments',  // 删除旧分段
    outputPattern
  ];
  
  const ffmpeg = spawn(ffmpegPath, ffmpegArgs, {
    stdio: ['pipe', 'pipe', 'pipe'],
    shell: true
  });

  ffmpeg.stdout.on('data', (data) => {
    console.log(`[FFmpeg] ${data.toString().trim()}`);
  });

  ffmpeg.stderr.on('data', (data) => {
    const output = data.toString().trim();
    if (output) console.log(`[FFmpeg] ${output}`);
  });

  ffmpeg.on('close', (code) => {
    console.log(`[FFmpeg] 进程退出，代码: ${code}`);
    // 10 秒后重启
    setTimeout(() => {
      console.log('重启 FFmpeg...');
      startFFmpegTranscoding();
    }, 10000);
  });

  ffmpeg.on('error', (err) => {
    console.error('[FFmpeg 错误]', err);
  });
}

// 需要单独的 RTMP 服务器，使用 node-media-server 但仅作为 RTMP 接收器
const NodeMediaServer = require('node-media-server');

const rtmpConfig = {
  rtmp: {
    port: 1935,
    chunk_size: 60000,
    gop_cache: true,
    ping: 30,
    ping_timeout: 60
  },
  http: {
    port: 0  // 禁用 HTTP 服务（我们用 Express）
  }
};

const nms = new NodeMediaServer(rtmpConfig);

nms.on('preConnect', (id, args) => {
  console.log('[RTMP] 客户端连接:', id, args.flashVer);
});

nms.on('postConnect', (id, args) => {
  console.log('[RTMP] 客户端已连接:', id);
});

nms.on('doneConnect', (id, args) => {
  console.log('[RTMP] 客户端断开:', id);
});

nms.on('prePublish', (id, StreamPath, args) => {
  console.log('[RTMP] 推流开始:', StreamPath);
});

nms.on('postPublish', (id, StreamPath, args) => {
  console.log('[RTMP] 推流已连接:', StreamPath);
});

nms.run();

console.log('====================================');
console.log('RTMP + HLS 服务器已启动！');
console.log('====================================');
console.log('OBS 推流配置：');
console.log('  服务器: rtmp://localhost/live');
console.log('  串流密钥: stream');
console.log('');
console.log('播放地址：');
console.log('  HLS: http://localhost:8888/live/stream/index.m3u8');
console.log('====================================');

// 启动 FFmpeg 转码
setTimeout(() => {
  startFFmpegTranscoding();
}, 2000);

process.on('SIGINT', () => {
  console.log('关闭服务器...');
  nms.stop();
  process.exit(0);
});
