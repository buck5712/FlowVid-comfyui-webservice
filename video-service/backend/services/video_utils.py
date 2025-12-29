"""
视频处理工具函数
"""
import subprocess
import json
import logging
from pathlib import Path

logger = logging.getLogger(__name__)


def get_video_duration(video_path: str) -> float:
    """
    获取视频时长（秒）
    
    Args:
        video_path: 视频文件路径
        
    Returns:
        视频时长（秒），如果失败返回 0
    """
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-show_entries', 'format=duration',
            '-of', 'json',
            str(video_path)
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode != 0:
            logger.error(f"ffprobe failed: {result.stderr}")
            return 0
        
        data = json.loads(result.stdout)
        duration = float(data.get('format', {}).get('duration', 0))
        
        logger.info(f"Video duration: {duration:.2f} seconds")
        return duration
        
    except subprocess.TimeoutExpired:
        logger.error(f"ffprobe timeout for {video_path}")
        return 0
    except Exception as e:
        logger.error(f"Failed to get video duration: {e}", exc_info=True)
        return 0


def calculate_output_frames(video_path: str, fps: int = 24) -> int:
    """
    根据视频时长计算输出帧数
    
    Args:
        video_path: 视频文件路径
        fps: 目标帧率（默认 24）
        
    Returns:
        输出帧数 = floor(视频秒数) × fps
    """
    duration = get_video_duration(video_path)
    
    if duration <= 0:
        logger.warning(f"Invalid video duration: {duration}, using default 362 frames")
        return 362  # 默认值
    
    # floor(秒数) × fps
    frame_count = int(duration) * fps
    
    logger.info(f"Calculated frames: floor({duration:.2f}) × {fps} = {frame_count}")
    return frame_count


def get_video_info(video_path: str) -> dict:
    """
    获取视频的详细信息
    
    Returns:
        {
            'duration': float,  # 秒
            'width': int,
            'height': int,
            'fps': float,
            'frame_count': int
        }
    """
    try:
        cmd = [
            'ffprobe',
            '-v', 'error',
            '-select_streams', 'v:0',
            '-show_entries', 'stream=width,height,r_frame_rate,nb_frames:format=duration',
            '-of', 'json',
            str(video_path)
        ]
        
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=10
        )
        
        if result.returncode != 0:
            logger.error(f"ffprobe failed: {result.stderr}")
            return {}
        
        data = json.loads(result.stdout)
        stream = data.get('streams', [{}])[0]
        format_info = data.get('format', {})
        
        # 解析帧率 (r_frame_rate 格式如 "24/1" 或 "30000/1001")
        fps_str = stream.get('r_frame_rate', '24/1')
        num, den = map(int, fps_str.split('/'))
        fps = num / den if den > 0 else 24
        
        info = {
            'duration': float(format_info.get('duration', 0)),
            'width': int(stream.get('width', 0)),
            'height': int(stream.get('height', 0)),
            'fps': fps,
            'frame_count': int(stream.get('nb_frames', 0))
        }
        
        logger.info(f"Video info: {info}")
        return info
        
    except Exception as e:
        logger.error(f"Failed to get video info: {e}", exc_info=True)
        return {}




