"""
OBS Studio streaming integration.
Handles RTMP push and HLS streaming configuration.
"""
import os
import subprocess
import threading
import time
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import httpx


class StreamStatus(Enum):
    """Stream status enum."""
    IDLE = "idle"
    STARTING = "starting"
    ACTIVE = "active"
    STOPPING = "stopping"
    STOPPED = "stopped"
    ERROR = "error"


@dataclass
class StreamConfig:
    """Stream configuration."""
    rtmp_url: str
    stream_key: str
    hls_output_path: str
    ffmpeg_path: str = "ffmpeg"
    segment_duration: int = 6  # HLS segment duration
    list_size: int = 10  # HLS playlist size


class StreamManager:
    """Manage OBS streaming and HLS output."""

    def __init__(self, config: StreamConfig):
        self.config = config
        self.status = StreamStatus.IDLE
        self.process: subprocess.Popen = None
        self.start_time: float = None

    def start_streaming(self, rtmp_url: str = None, stream_key: str = None) -> bool:
        """
        Start FFmpeg process to pull RTMP and output HLS.
        
        Args:
            rtmp_url: RTMP source URL (if different from config)
            stream_key: Stream key for authentication (if needed)
        
        Returns:
            True if started successfully
        """
        if self.status in (StreamStatus.STARTING, StreamStatus.ACTIVE):
            return False

        self.status = StreamStatus.STARTING
        
        rtmp = rtmp_url or self.config.rtmp_url
        key = stream_key or self.config.stream_key
        
        # Ensure output directory exists
        Path(self.config.hls_output_path).mkdir(parents=True, exist_ok=True)
        
        # FFmpeg command to pull RTMP and output HLS
        cmd = [
            self.config.ffmpeg_path,
            "-rtsp_transport", "tcp",
            "-i", f"{rtmp}/{key}",
            "-c:v", "copy",
            "-c:a", "copy",
            "-f", "hls",
            "-hls_time", str(self.config.segment_duration),
            "-hls_list_size", str(self.config.list_size),
            "-hls_flags", "delete_segments+append_list",
            os.path.join(self.config.hls_output_path, "stream.m3u8"),
        ]
        
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            self.start_time = time.time()
            self.status = StreamStatus.ACTIVE
            
            # Monitor process in background thread
            threading.Thread(target=self._monitor_process, daemon=True).start()
            
            return True
        except Exception as e:
            print(f"[StreamManager] 启动流媒体失败: {e}")
            self.status = StreamStatus.ERROR
            return False

    def stop_streaming(self) -> bool:
        """Stop FFmpeg process."""
        if self.status != StreamStatus.ACTIVE:
            return False

        self.status = StreamStatus.STOPPING
        
        try:
            if self.process:
                self.process.terminate()
                self.process.wait(timeout=5)
            self.status = StreamStatus.STOPPED
            return True
        except subprocess.TimeoutExpired:
            self.process.kill()
            self.status = StreamStatus.STOPPED
            return True
        except Exception as e:
            print(f"[StreamManager] 停止流媒体失败: {e}")
            self.status = StreamStatus.ERROR
            return False

    def get_status(self) -> dict:
        """Get current streaming status."""
        uptime = None
        if self.start_time and self.status == StreamStatus.ACTIVE:
            uptime = int(time.time() - self.start_time)
        
        return {
            "status": self.status.value,
            "uptime_seconds": uptime,
            "hls_url": f"file://{self.config.hls_output_path}/stream.m3u8",
        }

    def _monitor_process(self):
        """Monitor FFmpeg process for errors."""
        try:
            stdout, stderr = self.process.communicate(timeout=None)
            if self.process.returncode != 0:
                print(f"[StreamManager] FFmpeg 错误: {stderr}")
                self.status = StreamStatus.ERROR
        except Exception as e:
            print(f"[StreamManager] 进程监控异常: {e}")
            self.status = StreamStatus.ERROR


class OBSIntegration:
    """Integration with OBS Studio via WebSocket."""

    def __init__(self, obs_host: str = "localhost", obs_port: int = 4455, password: str = ""):
        """
        Initialize OBS WebSocket client.
        
        Args:
            obs_host: OBS WebSocket host
            obs_port: OBS WebSocket port
            password: OBS WebSocket server password (if set)
        """
        self.base_url = f"ws://{obs_host}:{obs_port}"
        self.password = password
        self.client = None

    def get_stream_settings(self) -> dict:
        """Get current OBS stream settings."""
        try:
            # This would require obs-websocket library
            # For now, return mock data
            return {
                "rtmp_url": "rtmp://localhost/live",
                "stream_key": "default_stream_key",
                "recording": False,
                "streaming": False,
            }
        except Exception as e:
            print(f"[OBSIntegration] 获取设置失败: {e}")
            return {}

    def start_streaming(self) -> bool:
        """Start streaming in OBS."""
        try:
            # This would require obs-websocket library
            # For now, return success
            print("[OBSIntegration] 开始 OBS 直播")
            return True
        except Exception as e:
            print(f"[OBSIntegration] 启动流媒体失败: {e}")
            return False

    def stop_streaming(self) -> bool:
        """Stop streaming in OBS."""
        try:
            print("[OBSIntegration] 停止 OBS 直播")
            return True
        except Exception as e:
            print(f"[OBSIntegration] 停止流媒体失败: {e}")
            return False

    def set_scene(self, scene_name: str) -> bool:
        """Switch OBS scene."""
        try:
            print(f"[OBSIntegration] 切换场景: {scene_name}")
            return True
        except Exception as e:
            print(f"[OBSIntegration] 切换场景失败: {e}")
            return False


def get_stream_manager() -> StreamManager:
    """Factory function to create StreamManager with config."""
    config = StreamConfig(
        rtmp_url=os.getenv("RTMP_SERVER_URL", "rtmp://localhost/live"),
        stream_key=os.getenv("STREAM_KEY", "default_key"),
        hls_output_path=os.getenv("HLS_OUTPUT_PATH", "/tmp/hls"),
    )
    return StreamManager(config)


def get_obs_integration() -> OBSIntegration:
    """Factory function to create OBSIntegration with config."""
    return OBSIntegration(
        obs_host=os.getenv("OBS_HOST", "localhost"),
        obs_port=int(os.getenv("OBS_PORT", "4455")),
        password=os.getenv("OBS_PASSWORD", ""),
    )
