"""
Simple FastAPI backend for ComfyUI Video Service
整合版 (Unified): Ovi V2 (8097) + Wan Animate (8096)
"""
import asyncio
import json
import logging
import os
import sys
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File, Form, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, FileResponse, StreamingResponse
import httpx
import shutil
import uuid as uuid_lib

# Database & Auth
from sqlalchemy.orm import Session

# 添加父目录到 Python 路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from services.comfyui_client import ComfyUIClient
from services.workflow_mapper_ovi import WorkflowMapperOvi, load_default_prompts_ovi
# 引入 Wan Animate (V1) 的 Mapper
from services.workflow_mapper_v1 import WorkflowMapper, load_default_prompts
# 引入 SteadyDancer 的 Mapper
from services.workflow_mapper_steadydancer import WorkflowMapperSteadyDancer, load_default_prompts_steadydancer

from services.video_utils import calculate_output_frames

from app.config import settings
from app.schemas import (
    GenerateVideoRequest, TaskResponse, StatusResponse, 
    VideoInfo, ResultResponse, HistoryResponse, TaskHistoryItem,
    QueueInfoResponse, QueueTaskInfo
)
from app.database import engine, Base, get_db, SessionLocal
from app.db_models import UsageLog, DownloadLog
from app.auth import get_current_user

# 配置日志
logging.basicConfig(
    level=getattr(logging, settings.log_level),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 初始化数据库
Base.metadata.create_all(bind=engine)

# 创建 FastAPI 应用
app = FastAPI(
    title="ComfyUI Video Service - Unified",
    description="Unified API for Ovi V2 and Wan Animate video generation",
    version="0.3.0"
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

# 掛載 frontend 靜態文件 (圖片等)
frontend_dir = Path(__file__).parent.parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")
    logger.info(f"Mounted static files: {frontend_dir}")

# ComfyUI 客户端
comfyui_client = ComfyUIClient(base_url=settings.comfyui_url)

# 任务存储（简单实现，生产环境应使用数据库）
# 扩充结构: {prompt_id: {..., user_uid: str, start_time: datetime, service_name: str}}
tasks_store: Dict[str, Dict[str, Any]] = {}

# 加载默认提示词
default_prompts_ovi = load_default_prompts_ovi()
default_prompts_v1 = load_default_prompts() # Wan Animate defaults
default_prompts_steadydancer = load_default_prompts_steadydancer() # SteadyDancer defaults

logger.info(f"Loaded Ovi prompts: {list(default_prompts_ovi.keys())}")
logger.info(f"Loaded Wan Animate prompts: {list(default_prompts_v1.keys())}")
logger.info(f"Loaded SteadyDancer prompts: {list(default_prompts_steadydancer.keys())}")


# API 端点
@app.get("/", response_class=HTMLResponse)
async def root():
    """返回 FlowVid 主界面"""
    html_path = Path(__file__).parent.parent.parent / "frontend" / "index.html"
    if html_path.exists():
        content = html_path.read_text(encoding='utf-8')
        # 簡單的模板替換，注入 Keycloak 設定
        content = content.replace('{{KEYCLOAK_URL}}', settings.keycloak_url)
        content = content.replace('{{KEYCLOAK_REALM}}', settings.keycloak_realm)
        return HTMLResponse(content=content)
    return HTMLResponse(content="<h1>ComfyUI Unified Service</h1><p>UI file not found</p>")


@app.get("/health")
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "comfyui_url": settings.comfyui_url,
        "auth": "Keycloak enabled",
        "services": ["ovi-v2", "wan-animate-v1"]
    }


async def save_upload_file(upload_file: UploadFile, comfyui_input_dir: str) -> str:
    """
    保存上传的文件到 ComfyUI input 目录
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


# ============================================================================
# V1 API Endpoints (Wan Animate - Ported from 8096)
# ============================================================================

@app.post("/api/v1/generate", response_model=TaskResponse)
async def generate_video_v1(
    background_tasks: BackgroundTasks,
    prompt: str = Form(default="A girl is dancing"),
    negative_prompt: str = Form(default="色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，残缺的，丑陋的，黑白照，低分辨率，混乱的，伪影，压缩失真，糟糕的构图，丑陋的，最低质量，低质量，最差质量，低细节的，残酷的，恶心的，不成熟的，涂鸦，业余的，过时的，奇怪的颜色，技能不足，过时的，损坏的，业余的，过度平滑的，糟糕的阴影"),
    frame_rate: int = Form(default=24),
    workflow_template: str = Form(default="wan-animate"),
    image_file: UploadFile = File(...),
    reference_file: UploadFile = File(...),
    video_file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user)
):
    """
    [V1] 提交 Wan Animate 视频生成任务
    """
    try:
        user_uid = current_user.get("preferred_username") or current_user.get("sub")
        logger.info(f"[V1] User {user_uid} requesting Wan Animate generation")

        # ComfyUI input 目录
        comfyui_input_dir = os.getenv("COMFYUI_INPUT_DIR", settings.comfyui_input_dir)
        if not Path(comfyui_input_dir).exists():
            raise HTTPException(status_code=500, detail=f"ComfyUI input directory not found")
        
        # 保存上传的文件
        logger.info("Saving uploaded files for V1...")
        image_filename = await save_upload_file(image_file, comfyui_input_dir)
        reference_filename = await save_upload_file(reference_file, comfyui_input_dir)
        video_filename = await save_upload_file(video_file, comfyui_input_dir)
        
        # 计算输出帧数
        video_full_path = Path(comfyui_input_dir) / video_filename
        output_frames = calculate_output_frames(str(video_full_path), fps=frame_rate)
        logger.info(f"Calculated output frames: {output_frames}")
        
        # 加载 workflow 模板 (注意路徑)
        template_path = Path(__file__).parent.parent.parent / "workflow-templates" / f"{workflow_template}.json"
        
        if not template_path.exists():
            raise HTTPException(status_code=404, detail=f"Workflow template '{workflow_template}' not found")
        
        # 创建 V1 Mapper
        mapper = WorkflowMapper(str(template_path))
        
        # 应用参数
        workflow = mapper.apply_parameters(
            prompt=prompt,
            image_path=image_filename,
            reference_image=reference_filename,
            load_video=video_filename,
            negative_prompt=negative_prompt,
            frame_rate=frame_rate,
            output_frames=output_frames
        )
        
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
            "start_time": datetime.utcnow(),
            "user_uid": user_uid,
            "service_name": "wan-animate",  # 標記為 V1 服務
            "request": {
                "prompt": prompt,
                "image_file": image_filename,
                "workflow": workflow_template
            }
        }
        
        background_tasks.add_task(monitor_task, prompt_id)
        
        return TaskResponse(
            task_id=prompt_id,
            status="pending",
            message="Wan Animate task submitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[V1] Error generating video: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/v1/queue", response_model=QueueInfoResponse)
async def get_queue_status_v1(current_user: dict = Depends(get_current_user)):
    """[V1] 获取队列状态 (Alias to global queue)"""
    return await get_queue_status_global(current_user)


@app.get("/api/v1/status/{task_id}", response_model=StatusResponse)
async def get_task_status_v1(task_id: str, current_user: dict = Depends(get_current_user)):
    """[V1] 获取任务状态 (Alias to global status)"""
    return await get_task_status(task_id, current_user)


# ============================================================================
# SteadyDancer API Endpoint
# ============================================================================

@app.post("/api/steadydancer/generate", response_model=TaskResponse)
async def generate_video_steadydancer(
    background_tasks: BackgroundTasks,
    image_file: UploadFile = File(...),
    video_file: UploadFile = File(...),
    prompt: str = Form(default="Human is dancing."),
    negative_prompt: str = Form(default="色调艳丽，过曝，静态，细节模糊不清，字幕，风格，作品，画作，画面，静止，整体发灰，最差质量，低质量，JPEG压缩残留，丑陋的，残缺的，多余的手指，画得不好的手部，画得不好的脸部，畸形的，毁容的，形态畸形的肢体，手指融合，静止不动的画面，杂乱的背景，三条腿，背景人很多，倒着走"),
    frame_rate: int = Form(default=30),
    seed: Optional[int] = Form(default=None),
    current_user: dict = Depends(get_current_user)
):
    """
    [SteadyDancer] 提交 SteadyDancer 视频生成任务
    """
    try:
        user_uid = current_user.get("preferred_username") or current_user.get("sub")
        logger.info(f"[SteadyDancer] User {user_uid} requesting generation")

        # ComfyUI input 目录
        comfyui_input_dir = os.getenv("COMFYUI_INPUT_DIR", settings.comfyui_input_dir)
        if not Path(comfyui_input_dir).exists():
            raise HTTPException(status_code=500, detail="ComfyUI input directory not found")
        
        # 保存上传的图像和视频文件
        image_filename = await save_upload_file(image_file, comfyui_input_dir)
        video_filename = await save_upload_file(video_file, comfyui_input_dir)
        logger.info(f"[SteadyDancer] Saved files: image={image_filename}, video={video_filename}")
        
        # 加载 SteadyDancer workflow
        template_path = Path(__file__).parent.parent.parent / "workflow-templates" / "SteadyDancer.json"
        if not template_path.exists():
            raise HTTPException(status_code=404, detail="SteadyDancer workflow template not found")
        
        mapper = WorkflowMapperSteadyDancer(str(template_path))
        workflow = mapper.apply_parameters(
            image=image_filename,
            video=video_filename,
            prompt=prompt,
            negative_prompt=negative_prompt,
            frame_rate=frame_rate,
            seed=seed
        )
        
        result = await comfyui_client.submit_workflow(workflow, params=None)
        if not result.get("success"):
            raise HTTPException(status_code=500, detail="Failed to submit workflow")
        
        prompt_id = result["prompt_id"]
        
        tasks_store[prompt_id] = {
            "task_id": prompt_id,
            "status": "pending",
            "progress": 0,
            "created_at": datetime.utcnow().isoformat(),
            "start_time": datetime.utcnow(),
            "user_uid": user_uid,
            "service_name": "steadydancer",
            "request": {
                "image_file": image_filename,
                "video_file": video_filename,
                "prompt": prompt
            }
        }
        
        background_tasks.add_task(monitor_task, prompt_id)
        
        return TaskResponse(
            task_id=prompt_id,
            status="pending",
            message="SteadyDancer task submitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[SteadyDancer] Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Ovi V2 API Endpoints (Original 8097)
# ============================================================================

@app.post("/api/generate", response_model=TaskResponse)
async def generate_video_ovi(
    background_tasks: BackgroundTasks,
    image_file: UploadFile = File(...),
    positive_prompt: str = Form(default=None),
    negative_prompt: str = Form(default=None),
    audio_positive_prompt: str = Form(default=None),
    audio_negative_prompt: str = Form(default=None),
    num_frames: int = Form(default=241),
    audio_length: int = Form(default=300),
    frame_rate: int = Form(default=24),
    seed: Optional[int] = Form(default=None),
    width: int = Form(default=960),
    height: int = Form(default=960),
    current_user: dict = Depends(get_current_user)
):
    """
    [Ovi] 提交 Ovi 视频生成任务
    """
    try:
        user_uid = current_user.get("preferred_username") or current_user.get("sub")
        logger.info(f"[Ovi] User {user_uid} requesting generation")

        # 使用默认提示词
        if positive_prompt is None: positive_prompt = default_prompts_ovi.get('positive_prompt', '')
        if negative_prompt is None: negative_prompt = default_prompts_ovi.get('negative_prompt', '')
        if audio_positive_prompt is None: audio_positive_prompt = default_prompts_ovi.get('audio_positive_prompt', '')
        if audio_negative_prompt is None: audio_negative_prompt = default_prompts_ovi.get('audio_negative_prompt', '')
        
        # ComfyUI input 目录
        comfyui_input_dir = os.getenv("COMFYUI_INPUT_DIR", settings.comfyui_input_dir)
        if not Path(comfyui_input_dir).exists():
            raise HTTPException(status_code=500, detail="ComfyUI input directory not found")
        
        # 保存上传的图片
        image_filename = await save_upload_file(image_file, comfyui_input_dir)
        
        # 加载 Ovi workflow
        template_path = Path(__file__).parent.parent.parent / "workflow-templates" / "wanvideo_2_2_5B_ovi_Raretutor.json"
        if not template_path.exists():
            raise HTTPException(status_code=404, detail="Ovi workflow template not found")
        
        mapper = WorkflowMapperOvi(str(template_path))
        workflow = mapper.apply_parameters(
            image=image_filename,
            positive_prompt=positive_prompt,
            negative_prompt=negative_prompt,
            audio_positive_prompt=audio_positive_prompt,
            audio_negative_prompt=audio_negative_prompt,
            num_frames=num_frames,
            audio_length=audio_length,
            frame_rate=frame_rate,
            seed=seed,
            width=width,
            height=height
        )
        
        result = await comfyui_client.submit_workflow(workflow, params=None)
        if not result.get("success"):
            raise HTTPException(status_code=500, detail="Failed to submit workflow")
        
        prompt_id = result["prompt_id"]
        
        tasks_store[prompt_id] = {
            "task_id": prompt_id,
            "status": "pending",
            "progress": 0,
            "created_at": datetime.utcnow().isoformat(),
            "start_time": datetime.utcnow(),
            "user_uid": user_uid,
            "service_name": "ovi-t2v",
            "request": {
                "image_file": image_filename,
                "num_frames": num_frames
            }
        }
        
        background_tasks.add_task(monitor_task, prompt_id)
        
        return TaskResponse(
            task_id=prompt_id,
            status="pending",
            message="Ovi task submitted successfully"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"[Ovi] Error: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


# ============================================================================
# Shared Endpoints
# ============================================================================

@app.get("/api/status/{task_id}", response_model=StatusResponse)
async def get_task_status(task_id: str, current_user: dict = Depends(get_current_user)):
    """获取任务状态"""
    try:
        progress = await comfyui_client.check_progress(task_id)
        queue_info = await comfyui_client.get_queue_info()
        queue_position = None
        tasks_ahead = None
        
        if progress["status"] == "pending":
            queue_position = queue_info.get("position_map", {}).get(task_id)
            if queue_position:
                tasks_ahead = queue_position - 1
        
        result_data = None
        
        if task_id in tasks_store:
            task_info = tasks_store[task_id]
            task_info["status"] = progress["status"]
            task_info["progress"] = progress["progress"]
            
            if progress["status"] == "completed":
                result = await comfyui_client.get_result(task_id)
                # Helper: Add Proxy URLs
                if result.get("success") and result.get("videos"):
                    for video in result["videos"]:
                        params = f"filename={video['filename']}"
                        if video.get("subfolder"): params += f"&subfolder={video['subfolder']}"
                        if video.get("type"): params += f"&type={video.get('type', 'output')}"
                        video["url"] = f"/api/view?{params}"
                task_info["result"] = result
                result_data = result
            else:
                result_data = progress.get("outputs")
        else:
            result_data = progress.get("outputs")
            if progress["status"] == "completed":
                result = await comfyui_client.get_result(task_id)
                if result.get("success") and result.get("videos"):
                    for video in result["videos"]:
                        params = f"filename={video['filename']}"
                        if video.get("subfolder"): params += f"&subfolder={video['subfolder']}"
                        if video.get("type"): params += f"&type={video.get('type', 'output')}"
                        video["url"] = f"/api/view?{params}"
                    result_data = result
        
        return StatusResponse(
            task_id=task_id,
            status=progress["status"],
            progress=progress.get("progress", 0),
            message=progress.get("error"),
            result=result_data,
            queue_position=queue_position,
            tasks_ahead=tasks_ahead
        )
        
    except Exception as e:
        logger.error(f"Error getting task status: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/result/{task_id}", response_model=ResultResponse)
async def get_task_result(task_id: str, current_user: dict = Depends(get_current_user)):
    """获取任务结果"""
    try:
        result = await comfyui_client.get_result(task_id)
        
        if not result.get("success"):
            if task_id not in tasks_store:
                raise HTTPException(status_code=404, detail="Task not found")
            
            task_info = tasks_store[task_id]
            if task_info["status"] != "completed":
                raise HTTPException(status_code=400, detail="Task not completed yet")
            
            result = task_info.get("result")
            if not result:
                raise HTTPException(status_code=404, detail="Result not available")
        
        videos = []
        for video in result.get("videos", []):
            params = f"filename={video['filename']}"
            if video.get("subfolder"): params += f"&subfolder={video['subfolder']}"
            if video.get("type"): params += f"&type={video.get('type', 'output')}"
            url = f"/api/view?{params}"
            videos.append({**video, "url": url})
        
        return {
            "task_id": task_id,
            "status": "completed",
            "videos": videos,
            "outputs": result.get("outputs", {})
        }
    except Exception as e:
        logger.error(f"Error getting result: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/tasks")
async def list_tasks(current_user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    """列出当前用户的所有任务"""
    user_uid = current_user.get("preferred_username") or current_user.get("sub")
    
    # 1. Active Tasks (Memory) - 重新驗證狀態
    active_tasks = []
    for task_id, info in tasks_store.items():
        if info.get("user_uid") == user_uid:
            # 如果任務顯示為 error，但實際上可能有結果，重新檢查
            status = info["status"]
            progress = info["progress"]
            
            if status == "error" and info.get("result"):
                # 有 result 代表可能已經成功，重新驗證
                result = info["result"]
                if result.get("success") and result.get("videos") and len(result["videos"]) > 0:
                    status = "completed"
                    progress = 100
                    # 更新內存中的狀態
                    info["status"] = "completed"
                    info["progress"] = 100
                    logger.info(f"Corrected status for task {task_id} from error to completed")
            
            active_tasks.append({
                "task_id": task_id,
                "status": status,
                "progress": progress,
                "created_at": info["created_at"],
                "service_name": info.get("service_name", "unknown")
            })
            
    # 2. History Tasks (DB) - 重新驗證歷史任務
    history_logs = db.query(UsageLog).filter(
        UsageLog.user_uid == user_uid
    ).order_by(UsageLog.created_at.desc()).limit(50).all()
    
    history_tasks = []
    active_ids = {t["task_id"] for t in active_tasks}
    
    for log in history_logs:
        if log.task_id in active_ids: continue
        
        # 如果資料庫標記為 FAILED，嘗試重新驗證
        status = "completed" if log.status == "SUCCESS" else "error"
        progress = 100 if log.status == "SUCCESS" else 0
        
        if log.status == "FAILED":
            try:
                # 嘗試從 ComfyUI 重新取得結果
                result = await comfyui_client.get_result(log.task_id)
                if result.get("success") and result.get("videos") and len(result["videos"]) > 0:
                    # 實際上有結果！更新狀態
                    status = "completed"
                    progress = 100
                    # 可選：更新資料庫記錄
                    log.status = "SUCCESS"
                    db.commit()
                    logger.info(f"Corrected DB status for task {log.task_id} from FAILED to SUCCESS")
            except Exception as e:
                logger.debug(f"Could not re-verify task {log.task_id}: {e}")
        
        history_tasks.append({
            "task_id": log.task_id,
            "status": status,
            "progress": progress,
            "created_at": log.created_at,
            "service_name": log.service_name
        })
    
    all_tasks = active_tasks + history_tasks
    # Simple sort helper
    all_tasks.sort(key=lambda x: str(x.get("created_at")), reverse=True)
    
    return {"tasks": all_tasks}


@app.get("/api/view")
async def proxy_comfyui_view(filename: str, subfolder: str = "", type: str = "output"):
    """代理 ComfyUI 的 view 端點 (解決 HTTPS/Mixed Content) - 僅用於預覽"""
    try:
        params = f"filename={filename}"
        if subfolder: params += f"&subfolder={subfolder}"
        if type: params += f"&type={type}"
        
        view_url = f"{settings.comfyui_url}/view?{params}"
        
        async with httpx.AsyncClient(timeout=httpx.Timeout(300.0)) as client:
            response = await client.get(view_url)
            response.raise_for_status()
            
            return StreamingResponse(
                iter([response.content]),
                media_type=response.headers.get("Content-Type", "application/octet-stream"),
                headers={
                    "Content-Disposition": response.headers.get("Content-Disposition", f'inline; filename="{filename}"'),
                    "Cache-Control": "public, max-age=3600"
                }
            )
    except Exception as e:
        logger.error(f"Error proxying view: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/download/{task_id}/video")
async def download_video(
    task_id: str,
    filename: str,
    request: Request,
    subfolder: str = "",
    type: str = "output",
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """下載影片端點 - 會記錄下載統計"""
    try:
        user_uid = current_user.get("preferred_username") or current_user.get("sub")
        
        # 從 tasks_store 或資料庫獲取 service_name
        service_name = "unknown"
        if task_id in tasks_store:
            service_name = tasks_store[task_id].get("service_name", "unknown")
        else:
            # 從資料庫查詢
            usage_log = db.query(UsageLog).filter(UsageLog.task_id == task_id).first()
            if usage_log:
                service_name = usage_log.service_name
        
        # 記錄下載到資料庫
        download_log = DownloadLog(
            user_uid=user_uid,
            task_id=task_id,
            filename=filename,
            service_name=service_name,
            ip_address=request.client.host,
            user_agent=request.headers.get("user-agent", "")[:500]
        )
        db.add(download_log)
        db.commit()
        
        logger.info(f"Download tracked: user={user_uid}, task={task_id}, file={filename}")
        
        # 代理下載請求到 ComfyUI
        params = f"filename={filename}"
        if subfolder: params += f"&subfolder={subfolder}"
        if type: params += f"&type={type}"
        
        view_url = f"{settings.comfyui_url}/view?{params}"
        
        async with httpx.AsyncClient(timeout=httpx.Timeout(300.0)) as client:
            response = await client.get(view_url)
            response.raise_for_status()
            
            # 強制設為下載（attachment）
            return StreamingResponse(
                iter([response.content]),
                media_type=response.headers.get("Content-Type", "video/mp4"),
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "Cache-Control": "no-cache"
                }
            )
            
    except Exception as e:
        logger.error(f"Error downloading video: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/queue", response_model=QueueInfoResponse)
async def get_queue_status_global(current_user: dict = Depends(get_current_user)):
    """获取队列状态"""
    try:
        result = await comfyui_client.get_queue_info()
        if not result.get("success"):
            raise HTTPException(status_code=500, detail="Failed to get queue info")
        
        running = [QueueTaskInfo(queue_number=t["queue_number"], prompt_id=t["prompt_id"] or "") for t in result.get("running_tasks", [])]
        pending = [QueueTaskInfo(queue_number=t["queue_number"], prompt_id=t["prompt_id"] or "", position=t.get("position")) for t in result.get("pending_tasks", [])]
        
        return QueueInfoResponse(
            success=True,
            running_count=result.get("running_count", 0),
            pending_count=result.get("pending_count", 0),
            running_tasks=running,
            pending_tasks=pending
        )
    except Exception as e:
        logger.error(f"Error getting queue: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))


async def monitor_task(task_id: str):
    """后台监控任务进度"""
    try:
        logger.info(f"Monitoring task: {task_id}")
        while True:
            await asyncio.sleep(2)
            if task_id not in tasks_store: break
            
            task_info = tasks_store[task_id]
            progress = await comfyui_client.check_progress(task_id)
            task_info["status"] = progress["status"]
            task_info["progress"] = progress["progress"]
            
            if progress["status"] in ["completed", "error"]:
                # DB Logging logic
                end_time = datetime.utcnow()
                start_time = task_info.get("start_time", end_time)
                execution_time = (end_time - start_time).total_seconds()
                
                status_db = "FAILED"
                if progress["status"] == "completed":
                    result = await comfyui_client.get_result(task_id)
                    task_info["result"] = result
                    if result.get("success") and result.get("videos") and len(result["videos"]) > 0:
                        status_db = "SUCCESS"
                        # 保持 completed 狀態，不要改為 error
                        logger.info(f"Task {task_id} completed successfully with {len(result['videos'])} video(s)")
                    else:
                         task_info["status"] = "error"
                         task_info["message"] = "No video output found"
                         logger.warning(f"Task {task_id} completed but no videos found")
                else:
                    task_info["message"] = progress.get("error", "Task failed")
                    logger.error(f"Task {task_id} failed: {task_info['message']}")

                # Write to DB
                try:
                    db = SessionLocal()
                    new_log = UsageLog(
                        user_uid=task_info.get("user_uid", "unknown"),
                        task_id=task_id,
                        service_name=task_info.get("service_name", "unknown"),
                        status=status_db,
                        video_duration=0.0,
                        gpu_execution_time=execution_time,
                        created_at=start_time
                    )
                    db.add(new_log)
                    db.commit()
                    db.close()
                except Exception as db_err:
                    logger.error(f"DB Log Error: {db_err}")
                
                break
                
    except Exception as e:
        logger.error(f"Monitor Error {task_id}: {e}", exc_info=True)
        if task_id in tasks_store:
            tasks_store[task_id]["status"] = "error"


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main_simple:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level=settings.log_level.lower()
    )
