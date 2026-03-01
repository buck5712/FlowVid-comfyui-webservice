"""
Pydantic models for API requests and responses
"""
from typing import Optional, Dict, Any, List
from pydantic import BaseModel, Field


class GenerateVideoRequest(BaseModel):
    """视频生成请求"""
    
    # Level 1: 必须参数（但有默认值）
    prompt: str = Field(
        default="A girl is dancing",
        description="视频生成提示词"
    )
    image_path: str = Field(
        ...,
        description="主输入图像路径（相对于 ComfyUI input 目录）"
    )
    reference_image: str = Field(
        ...,
        description="参考图像路径（相对于 ComfyUI input 目录）"
    )
    load_video: str = Field(
        ...,
        description="输入视频路径（相对于 ComfyUI input 目录）"
    )
    
    # Level 2: 常用可选参数
    negative_prompt: str = Field(
        default="色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，残缺的，丑陋的，黑白照，低分辨率，混乱的，伪影，压缩失真，糟糕的构图，丑陋的，最低质量，低质量，最差质量，低细节的，残酷的，恶心的，不成熟的，涂鸦，业余的，过时的，奇怪的颜色，技能不足，过时的，损坏的，业余的，过度平滑的，糟糕的阴影",
        description="负面提示词"
    )
    frame_rate: int = Field(
        default=24,
        ge=1,
        le=60,
        description="输出视频帧率"
    )
    
    # 保留 workflow 模板名称选项
    workflow_template: str = Field(
        default="wan-animate",
        description="使用的 workflow 模板"
    )


class TaskResponse(BaseModel):
    """任务响应"""
    task_id: str
    status: str
    message: str


class StatusResponse(BaseModel):
    """状态响应"""
    task_id: str
    status: str
    progress: float
    message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    queue_position: Optional[int] = None  # 在队列中的位置（如果pending）
    tasks_ahead: Optional[int] = None  # 前面还有几个任务


class VideoInfo(BaseModel):
    """视频信息"""
    filename: str
    url: str
    subfolder: str = ""
    type: str = "output"
    format: str = "video"


class ResultResponse(BaseModel):
    """结果响应"""
    task_id: str
    status: str
    videos: List[VideoInfo]
    outputs: Dict[str, Any] = {}


class TaskHistoryItem(BaseModel):
    """历史任务项目"""
    task_id: str
    status: str
    has_result: bool = False
    created_at: Optional[str] = None


class HistoryResponse(BaseModel):
    """历史任务列表响应"""
    success: bool
    tasks: List[TaskHistoryItem]
    total: int


class QueueTaskInfo(BaseModel):
    """队列任务信息"""
    queue_number: int
    prompt_id: str
    position: Optional[int] = None  # 在等待队列中的位置


class QueueInfoResponse(BaseModel):
    """队列信息响应"""
    success: bool
    running_count: int
    pending_count: int
    running_tasks: List[QueueTaskInfo]
    pending_tasks: List[QueueTaskInfo]


