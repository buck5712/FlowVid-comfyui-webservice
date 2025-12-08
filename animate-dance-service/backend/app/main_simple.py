"""
Simple FastAPI backend for ComfyUI Video Service
快速原型 - 阶段 1
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, Form, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
import httpx
import shutil
import uuid as uuid_lib

# 添加父目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.comfyui_client import ComfyUIClient
from services.workflow_mapper import WorkflowMapper, load_default_prompts
from services.video_utils import calculate_output_frames
from app.config import settings
from app.models import (
    GenerateVideoRequest, TaskResponse, StatusResponse, 
    VideoInfo, ResultResponse, HistoryResponse, TaskHistoryItem,
    QueueInfoResponse, QueueTaskInfo
)

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="ComfyUI Video Service",
    description="Simple API for ComfyUI video generation",
    version="0.1.0"
)

# CORS 配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 创建必要的目录
Path(settings.upload_dir).mkdir(parents=True, exist_ok=True)
Path(settings.temp_dir).mkdir(parents=True, exist_ok=True)

# ComfyUI 客户端
comfyui_client = ComfyUIClient(base_url=settings.comfyui_url)

# 任务存储（简单实现，生产环境应使用数据库）
tasks_store: Dict[str, Dict[str, Any]] = {}

# 加载默认提示词
default_prompts = load_default_prompts()
logger.info(f"Loaded default prompts: {list(default_prompts.keys())}")


# API 端点
@app.get("/", response_class=HTMLResponse)
async def root():
    """返回测试界面"""
    html_path = Path(__file__).parent.parent.parent / "frontend" / "test.html"
    if html_path.exists():
        return HTMLResponse(content=html_path.read_text(encoding='utf-8'))
    return HTMLResponse(content="<h1>ComfyUI Video Service</h1><p>Test UI not found</p>")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "comfyui_url": settings.comfyui_url
    }


async def save_upload_file(upload_file: UploadFile, comfyui_input_dir: str) -> str:
    """
    保存上传的文件到 ComfyUI input 目录
    
    Args:
        upload_file: FastAPI UploadFile 对象
        comfyui_input_dir: ComfyUI input 目录路径
        
    Returns:
        保存的文件名
    """
    # 生成唯一文件名
    file_ext = Path(upload_file.filename).suffix
    unique_filename = f"{uuid_lib.uuid4().hex[:12]}_{upload_file.filename}"
    
    # 保存路径
    save_path = Path(comfyui_input_dir) / unique_filename
    
    # 保存文件
    with save_path.open("wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    
    logger.info(f"Saved uploaded file: {unique_filename}")
    return unique_filename


@app.post("/api/generate", response_model=TaskResponse)
async def generate_video(
    background_tasks: BackgroundTasks,
    prompt: str = Form(default="A girl is dancing"),
    negative_prompt: str = Form(default="色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，残缺的，丑陋的，黑白照，低分辨率，混乱的，伪影，压缩失真，糟糕的构图，丑陋的，最低质量，低质量，最差质量，低细节的，残酷的，恶心的，不成熟的，涂鸦，业余的，过时的，奇怪的颜色，技能不足，过时的，损坏的，业余的，过度平滑的，糟糕的阴影"),
    frame_rate: int = Form(default=24),
    workflow_template: str = Form(default="wan-animate"),
    image_file: UploadFile = File(...),
    reference_file: UploadFile = File(...),
    video_file: UploadFile = File(...)
):
    """
    提交视频生成任务（支持文件上传）
    
    必须参数:
    - image_file: 主输入图像文件
    - reference_file: 参考图像文件
    - video_file: 输入视频文件
    
    可选参数:
    - prompt: 提示词（有默认值）
    - negative_prompt: 负面提示词（有默认值）
    - frame_rate: 帧率（默认24）
    """
    try:
        # ComfyUI input 目录（支持环境变量覆盖）
        comfyui_input_dir = os.getenv("COMFYUI_INPUT_DIR", settings.comfyui_input_dir)
        
        # 检查目录是否存在
        if not Path(comfyui_input_dir).exists():
            raise HTTPException(
                status_code=500,
                detail=f"ComfyUI input directory not found: {comfyui_input_dir}"
            )
        
        # 保存上传的文件
        logger.info("Saving uploaded files...")
        image_filename = await save_upload_file(image_file, comfyui_input_dir)
        reference_filename = await save_upload_file(reference_file, comfyui_input_dir)
        video_filename = await save_upload_file(video_file, comfyui_input_dir)
        
        logger.info(f"Files saved: image={image_filename}, reference={reference_filename}, video={video_filename}")
        
        # 计算输出帧数（基于上传的视频长度）
        video_full_path = Path(comfyui_input_dir) / video_filename
        output_frames = calculate_output_frames(str(video_full_path), fps=frame_rate)
        logger.info(f"Calculated output frames: {output_frames} (based on input video duration)")
        
        # 加载 workflow 模板
        template_path = Path(__file__).parent.parent.parent / "workflow-templates" / f"{workflow_template}.json"
        
        if not template_path.exists():
            raise HTTPException(
                status_code=404, 
                detail=f"Workflow template '{workflow_template}' not found. Available: wan-animate"
            )
        
        # 创建 workflow mapper
        mapper = WorkflowMapper(str(template_path))
        
        # 应用参数到 workflow（包含动态计算的输出帧数）
        workflow = mapper.apply_parameters(
            prompt=prompt,
            image_path=image_filename,
            reference_image=reference_filename,
            load_video=video_filename,
            negative_prompt=negative_prompt,
            frame_rate=frame_rate,
            output_frames=output_frames  # 动态帧数
        )
        
        logger.info(f"Applying parameters: prompt={prompt[:50]}...")
        
        # 提交到 ComfyUI
        result = await comfyui_client.submit_workflow(workflow, params=None)
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to submit workflow"))
        
        prompt_id = result["prompt_id"]
        
        # 存储任务信息
        tasks_store[prompt_id] = {
            "task_id": prompt_id,
            "status": "pending",
            "progress": 0,
            "created_at": datetime.utcnow().isoformat(),
            "request": {
                "prompt": prompt,
                "image_file": image_filename,
                "reference_file": reference_filename,
                "video_file": video_filename,
                "frame_rate": frame_rate
            }
        }
        
        # 后台监控任务
        background_tasks.add_task(monitor_task, prompt_id)
        
        logger.info(f"Created task: {prompt_id}")
        
        return TaskResponse(
            task_id=prompt_id,
            status="pending",
            message="Task submitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error generating video: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/status/{task_id}", response_model=StatusResponse)
async def get_task_status(task_id: str):
    """
    获取任务状态（包括队列位置信息）
    """
    try:
        # 先检查 ComfyUI 历史（即使不在 tasks_store 中也能查询）
        progress = await comfyui_client.check_progress(task_id)
        
        # 获取队列信息以确定位置
        queue_info = await comfyui_client.get_queue_info()
        queue_position = None
        tasks_ahead = None
        
        if progress["status"] == "pending":
            # 在等待队列中，查找位置
            queue_position = queue_info.get("position_map", {}).get(task_id)
            if queue_position:
                tasks_ahead = queue_position - 1
        
        # 準備返回數據
        result_data = None
        
        # 如果任务在 tasks_store 中，更新信息
        if task_id in tasks_store:
            task_info = tasks_store[task_id]
            task_info["status"] = progress["status"]
            task_info["progress"] = progress["progress"]
            
            if progress["status"] == "completed":
                # 获取结果
                result = await comfyui_client.get_result(task_id)
                # 修復影片URL為 FastAPI 代理端點（避免混合內容問題）
                if result.get("success") and result.get("videos"):
                    for video in result["videos"]:
                        params = f"filename={video['filename']}"
                        if video.get("subfolder"):
                            params += f"&subfolder={video['subfolder']}"
                        if video.get("type"):
                            params += f"&type={video.get('type', 'output')}"
                        # 使用相對路徑，讓瀏覽器自動使用當前協議和域名
                        video["url"] = f"/api/view?{params}"
                task_info["result"] = result
                result_data = result
            else:
                # 如果還在處理中，使用 outputs（如果有的話）
                result_data = progress.get("outputs")
        else:
            # 不在 tasks_store 中，但从 ComfyUI 历史查询到
            result_data = progress.get("outputs")
            # 如果已完成，嘗試獲取完整結果（包含影片URL）
            if progress["status"] == "completed":
                result = await comfyui_client.get_result(task_id)
                if result.get("success") and result.get("videos"):
                    for video in result["videos"]:
                        params = f"filename={video['filename']}"
                        if video.get("subfolder"):
                            params += f"&subfolder={video['subfolder']}"
                        if video.get("type"):
                            params += f"&type={video.get('type', 'output')}"
                        # 使用相對路徑，讓瀏覽器自動使用當前協議和域名
                        video["url"] = f"/api/view?{params}"
                    result_data = result
        
        # 統一返回響應
        return StatusResponse(
            task_id=task_id,
            status=progress["status"],
            progress=progress.get("progress", 0),
            message=progress.get("error"),
            result=result_data,
            queue_position=queue_position,
            tasks_ahead=tasks_ahead
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/result/{task_id}", response_model=ResultResponse)
async def get_task_result(task_id: str):
    """
    获取任务结果（包括视频文件信息）
    """
    try:
        # 先尝试从 ComfyUI 历史查询（即使不在 tasks_store 中）
        result = await comfyui_client.get_result(task_id)
        
        if not result.get("success"):
            # 如果不在历史中，检查 tasks_store
            if task_id not in tasks_store:
                raise HTTPException(status_code=404, detail="Task not found")
            
            task_info = tasks_store[task_id]
            if task_info["status"] != "completed":
                raise HTTPException(status_code=400, detail="Task not completed yet")
            
            result = task_info.get("result")
            if not result:
                raise HTTPException(status_code=404, detail="Result not available")
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail="Failed to get result")
        
        # 构建视频访问 URL（使用 FastAPI 代理端點，避免混合內容問題）
        videos = []
        for video in result.get("videos", []):
            # 使用 FastAPI 代理端點（同域名，避免 HTTPS 混合內容問題）
            params = f"filename={video['filename']}"
            if video.get("subfolder"):
                params += f"&subfolder={video['subfolder']}"
            if video.get("type"):
                params += f"&type={video.get('type', 'output')}"
            # 使用相對路徑，讓瀏覽器自動使用當前協議和域名
            url = f"/api/view?{params}"
            
            videos.append({
                **video,
                "url": url
            })
        
        return {
            "task_id": task_id,
            "status": "completed",
            "videos": videos,
            "outputs": result.get("outputs", {})
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task result: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tasks")
async def list_tasks():
    """
    列出所有任务（从内存 tasks_store）
    """
    return {
        "tasks": [
            {
                "task_id": task_id,
                "status": info["status"],
                "progress": info["progress"],
                "created_at": info["created_at"]
            }
            for task_id, info in tasks_store.items()
        ]
    }


@app.get("/api/history", response_model=HistoryResponse)
async def get_all_history():
    """
    获取所有历史任务（从 ComfyUI 历史查询）
    """
    try:
        result = await comfyui_client.get_all_history()
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to get history"))
        
        tasks = []
        for task_data in result.get("tasks", []):
            # 尝试从 tasks_store 获取创建时间
            created_at = None
            if task_data["task_id"] in tasks_store:
                created_at = tasks_store[task_data["task_id"]].get("created_at")
            
            tasks.append(TaskHistoryItem(
                task_id=task_data["task_id"],
                status=task_data["status"],
                has_result=task_data["has_result"],
                created_at=created_at
            ))
        
        return HistoryResponse(
            success=True,
            tasks=tasks,
            total=len(tasks)
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting history: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/view")
async def proxy_comfyui_view(
    filename: str,
    subfolder: str = "",
    type: str = "output"
):
    """
    代理 ComfyUI 的 view 端點（解決 HTTPS 混合內容問題）
    讓前端通過同一個域名訪問影片，避免混合內容錯誤
    """
    try:
        # 構建 ComfyUI view URL（使用內部地址）
        params = f"filename={filename}"
        if subfolder:
            params += f"&subfolder={subfolder}"
        if type:
            params += f"&type={type}"
        
        view_url = f"{settings.comfyui_url}/view?{params}"
        
        # 從 ComfyUI 獲取文件
        async with httpx.AsyncClient(timeout=httpx.Timeout(300.0)) as client:
            response = await client.get(view_url)
            response.raise_for_status()
            
            # 獲取 Content-Type
            content_type = response.headers.get("Content-Type", "application/octet-stream")
            
            # 返回流式響應
            return StreamingResponse(
                iter([response.content]),
                media_type=content_type,
                headers={
                    "Content-Disposition": response.headers.get("Content-Disposition", f'inline; filename="{filename}"'),
                    "Cache-Control": "public, max-age=3600"
                }
            )
            
    except httpx.HTTPError as e:
        logger.error(f"Failed to proxy ComfyUI view: {e}")
        raise HTTPException(status_code=502, detail=f"Failed to fetch file from ComfyUI: {str(e)}")
    except Exception as e:
        logger.error(f"Error proxying ComfyUI view: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/queue", response_model=QueueInfoResponse)
async def get_queue_status():
    """
    获取队列状态（运行中、等待中、位置）
    """
    try:
        result = await comfyui_client.get_queue_info()
        
        if not result.get("success"):
            raise HTTPException(status_code=500, detail=result.get("error", "Failed to get queue info"))
        
        running_tasks = [
            QueueTaskInfo(
                queue_number=task["queue_number"],
                prompt_id=task["prompt_id"] or ""
            )
            for task in result.get("running_tasks", [])
        ]
        
        pending_tasks = [
            QueueTaskInfo(
                queue_number=task["queue_number"],
                prompt_id=task["prompt_id"] or "",
                position=task.get("position")
            )
            for task in result.get("pending_tasks", [])
        ]
        
        return QueueInfoResponse(
            success=True,
            running_count=result.get("running_count", 0),
            pending_count=result.get("pending_count", 0),
            running_tasks=running_tasks,
            pending_tasks=pending_tasks
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting queue status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


async def monitor_task(task_id: str):
    """
    后台监控任务进度
    """
    try:
        logger.info(f"Monitoring task: {task_id}")
        
        while True:
            await asyncio.sleep(2)  # 每2秒检查一次
            
            if task_id not in tasks_store:
                break
            
            task_info = tasks_store[task_id]
            
            # 检查进度
            progress = await comfyui_client.check_progress(task_id)
            task_info["status"] = progress["status"]
            task_info["progress"] = progress["progress"]
            
            logger.debug(f"Task {task_id}: {progress['status']} - {progress['progress']}%")
            
            if progress["status"] in ["completed", "error"]:
                if progress["status"] == "completed":
                    # 获取结果
                    result = await comfyui_client.get_result(task_id)
                    task_info["result"] = result
                    logger.info(f"Task {task_id} completed successfully")
                else:
                    task_info["message"] = progress.get("error", "Task failed")
                    logger.error(f"Task {task_id} failed: {task_info['message']}")
                break
                
    except Exception as e:
        logger.error(f"Error monitoring task {task_id}: {e}", exc_info=True)
        if task_id in tasks_store:
            tasks_store[task_id]["status"] = "error"
            tasks_store[task_id]["message"] = str(e)


if __name__ == "__main__":
    import uvicorn
    
    logger.info(f"Starting ComfyUI Video Service on {settings.api_host}:{settings.api_port}")
    logger.info(f"ComfyUI URL: {settings.comfyui_url}")
    logger.info(f"Debug mode: {settings.debug}")
    
    uvicorn.run(
        "main_simple:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )

