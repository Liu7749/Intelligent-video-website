const NodeMediaServer = require('node-media-server');
const path = require('path');

const config = {
  rtmp: {
    port: 1935,
    chunk_size: 60000,
    gop_cache: true,
    ping: 30,
    ping_timeout: 60
  },
  http: {
    port: 8888,
    allow_origin: '*',
    mediaroot: path.join(__dirname, 'media')
  },
  trans: {
    ffmpeg: 'C:\\ProgramData\\chocolatey\\bin\\ffmpeg.exe',
    tasks: [
      {
        app: 'live',
        hls: true,
        hlsFlags: '[hls_time=2:hls_list_size=5:hls_wrap=10]',
        hlsKeep: false
      }
    ]
  }
};

var nms = new NodeMediaServer(config);
nms.run();

console.log('====================================');
console.log('RTMP 服务器已启动！');
console.log('====================================');
console.log('OBS 推流配置：');
console.log('  服务器: rtmp://localhost/live');
console.log('  串流密钥: stream');
console.log('');
console.log('播放地址：');
console.log('  HLS: http://localhost:8888/live/stream/index.m3u8');
console.log('  RTMP: rtmp://localhost/live/stream');
console.log('====================================');
