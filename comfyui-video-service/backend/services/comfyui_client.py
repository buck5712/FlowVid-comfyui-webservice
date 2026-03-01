"""
ComfyUI API Client
封装 ComfyUI API 调用
"""
import asyncio
import json
import uuid
from typing import Dict, Any, Optional
from pathlib import Path
import httpx
import websockets
import logging

logger = logging.getLogger(__name__)


class ComfyUIClient:
    """ComfyUI API 客户端"""
    
    def __init__(self, base_url: str = "http://localhost:8189"):
        self.base_url = base_url.rstrip('/')
        self.ws_url = base_url.replace('http://', 'ws://').replace('https://', 'wss://')
        self.client_id = str(uuid.uuid4())
        self.timeout = httpx.Timeout(300.0, connect=10.0)  # 5分钟超时
        
    async def submit_workflow(
        self,
        workflow: Dict[str, Any],
        params: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        提交 workflow 到 ComfyUI
        
        Args:
            workflow: ComfyUI workflow JSON
            params: 要修改的参数 {node_id: {input_name: value}}
            
        Returns:
            {
                "success": bool,
                "prompt_id": str,
                "client_id": str
            }
        """
        try:
            # 修改 workflow 参数
            if params:
                workflow = self._apply_params(workflow, params)
            
            # 提交到 ComfyUI
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(
                    f"{self.base_url}/prompt",
                    json={
                        "prompt": workflow,
                        "client_id": self.client_id
                    }
                )
                response.raise_for_status()
                result = response.json()
                
                logger.info(f"Submitted workflow, prompt_id: {result.get('prompt_id')}")
                
                return {
                    "success": True,
                    "prompt_id": result.get("prompt_id"),
                    "client_id": self.client_id
                }
                
        except httpx.HTTPStatusError as e:
            error_body = e.response.text
            logger.error(f"Failed to submit workflow: {e}")
            logger.error(f"ComfyUI response body: {error_body}")
            return {
                "success": False,
                "error": str(e)
            }
        except Exception as e:
            logger.error(f"Failed to submit workflow: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    async def check_progress(self, prompt_id: str) -> Dict[str, Any]:
        """
        检查 workflow 执行进度
        
        Returns:
            {
                "status": "pending" | "running" | "completed" | "error",
                "progress": float (0-100),
                "current_node": str,
                "outputs": dict (if completed)
            }
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # 检查历史记录
                response = await client.get(f"{self.base_url}/history/{prompt_id}")
                response.raise_for_status()
                history = response.json()
                
                if prompt_id in history:
                    # 任务已完成
                    task_info = history[prompt_id]
                    outputs = task_info.get("outputs", {})
                    
                    return {
                        "status": "completed",
                        "progress": 100,
                        "outputs": outputs
                    }
                
                # 检查队列
                response = await client.get(f"{self.base_url}/queue")
                response.raise_for_status()
                queue_info = response.json()
                
                # 检查是否在运行队列
                for item in queue_info.get("queue_running", []):
                    if item[1] == prompt_id:
                        return {
                            "status": "running",
                            "progress": 50,
                            "current_node": "Processing..."
                        }
                
                # 检查是否在等待队列
                for item in queue_info.get("queue_pending", []):
                    if item[1] == prompt_id:
                        return {
                            "status": "pending",
                            "progress": 0
                        }
                
                # 未找到，可能已失败或被取消
                return {
                    "status": "error",
                    "progress": 0,
                    "error": "Task not found in queue or history"
                }
                
        except Exception as e:
            logger.error(f"Failed to check progress: {e}")
            return {
                "status": "error",
                "progress": 0,
                "error": str(e)
            }
    
    async def get_result(self, prompt_id: str) -> Dict[str, Any]:
        """
        获取生成结果
        
        Returns:
            {
                "success": bool,
                "outputs": dict,
                "videos": list of {filename, subfolder, type}
            }
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/history/{prompt_id}")
                response.raise_for_status()
                history = response.json()
                
                if prompt_id not in history:
                    return {
                        "success": False,
                        "error": "Prompt not found in history"
                    }
                
                task_info = history[prompt_id]
                outputs = task_info.get("outputs", {})
                
                # 自動搜尋所有節點的視頻輸出（支援多種 workflow）
                videos = []
                # 常見的視頻輸出節點 ID (優先級順序)
                target_nodes = ["67", "88", "135", "37", "54", "69"]  # 67: Wan Animate, 88: Ovi, 135: SteadyDancer, 其他: 備用
                
                # 首先嘗試已知的目標節點
                found_in_target = False
                for target_node in target_nodes:
                    if target_node in outputs:
                        node_output = outputs[target_node]
                        logger.info(f"Checking node {target_node}, keys: {list(node_output.keys())}")
                        
                        # VHS_VideoCombine 輸出在 "gifs" 鍵中（即使是 mp4）
                        output_files = []
                        if "gifs" in node_output:
                            output_files.extend(node_output["gifs"])
                        if "videos" in node_output:
                            output_files.extend(node_output["videos"])
                        
                        if output_files:
                            found_in_target = True
                            for item in output_files:
                                filename = item.get("filename", "")
                                actual_format = "video"
                                if filename.endswith('.mp4'):
                                    actual_format = "mp4"
                                elif filename.endswith('.gif'):
                                    actual_format = "gif"
                                elif filename.endswith(('.avi', '.mov', '.webm')):
                                    actual_format = "video"
                                
                                videos.append({
                                    "filename": filename,
                                    "subfolder": item.get("subfolder", ""),
                                    "type": item.get("type", "output"),
                                    "format": actual_format
                                })
                            
                            # 也檢查 images（以防萬一）
                            if "images" in node_output:
                                for img in node_output["images"]:
                                    if img["filename"].endswith(('.mp4', '.avi', '.mov', '.webm')):
                                        videos.append({
                                            "filename": img["filename"],
                                            "subfolder": img.get("subfolder", ""),
                                            "type": img.get("type", "output"),
                                            "format": "video"
                                        })
                            
                            logger.info(f"Extracted {len(videos)} video(s) from node {target_node}")
                            break  # 找到就停止搜尋
                
                # 如果目標節點都沒有，搜尋所有節點
                if not found_in_target:
                    logger.warning(f"Target nodes not found, searching all nodes...")
                    for node_id, node_output in outputs.items():
                        if isinstance(node_output, dict):
                            output_files = []
                            if "gifs" in node_output:
                                output_files.extend(node_output["gifs"])
                            if "videos" in node_output:
                                output_files.extend(node_output["videos"])
                            
                            for item in output_files:
                                filename = item.get("filename", "")
                                if filename.endswith(('.mp4', '.avi', '.mov', '.webm', '.gif')):
                                    videos.append({
                                        "filename": filename,
                                        "subfolder": item.get("subfolder", ""),
                                        "type": item.get("type", "output"),
                                        "format": "video"
                                    })
                    
                    if videos:
                        logger.info(f"Extracted {len(videos)} video(s) from fallback search")
                
                return {
                    "success": True,
                    "outputs": outputs,
                    "videos": videos
                }
                
        except Exception as e:
            logger.error(f"Failed to get result: {e}")
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_view_url(self, filename: str, subfolder: str = "", file_type: str = "output") -> str:
        """获取文件访问 URL"""
        params = f"filename={filename}"
        if subfolder:
            params += f"&subfolder={subfolder}"
        if file_type:
            params += f"&type={file_type}"
        return f"{self.base_url}/view?{params}"
    
    async def download_file(self, filename: str, save_path: str, subfolder: str = "", file_type: str = "output") -> bool:
        """下载生成的文件"""
        try:
            url = self.get_view_url(filename, subfolder, file_type)
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(url)
                response.raise_for_status()
                
                # 保存文件
                Path(save_path).parent.mkdir(parents=True, exist_ok=True)
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                
                logger.info(f"Downloaded file to: {save_path}")
                return True
                
        except Exception as e:
            logger.error(f"Failed to download file: {e}")
            return False
    
    async def monitor_progress_ws(self, prompt_id: str, callback):
        """
        通过 WebSocket 实时监控进度
        
        Args:
            prompt_id: 任务 ID
            callback: 回调函数 callback(progress_data)
        """
        try:
            uri = f"{self.ws_url}/ws?clientId={self.client_id}"
            async with websockets.connect(uri) as websocket:
                logger.info(f"WebSocket connected for prompt {prompt_id}")
                
                while True:
                    message = await websocket.recv()
                    data = json.loads(message)
                    
                    # 处理不同类型的消息
                    if data.get("type") == "progress":
                        progress_data = data.get("data", {})
                        await callback({
                            "type": "progress",
                            "value": progress_data.get("value", 0),
                            "max": progress_data.get("max", 100)
                        })
                    
                    elif data.get("type") == "executing":
                        node_data = data.get("data", {})
                        if node_data.get("node") is None and node_data.get("prompt_id") == prompt_id:
                            # 执行完成
                            await callback({
                                "type": "completed",
                                "prompt_id": prompt_id
                            })
                            break
                    
                    elif data.get("type") == "execution_error":
                        await callback({
                            "type": "error",
                            "error": data.get("data", {})
                        })
                        break
                        
        except Exception as e:
            logger.error(f"WebSocket error: {e}")
            await callback({
                "type": "error",
                "error": str(e)
            })
    
    def _apply_params(self, workflow: Dict[str, Any], params: Dict[str, Any]) -> Dict[str, Any]:
        """应用参数到 workflow"""
        import copy
        workflow = copy.deepcopy(workflow)
        
        for node_id, node_params in params.items():
            if node_id in workflow:
                for param_name, param_value in node_params.items():
                    if "inputs" in workflow[node_id]:
                        workflow[node_id]["inputs"][param_name] = param_value
        
        return workflow
    
    async def load_workflow_template(self, template_path: str) -> Dict[str, Any]:
        """加载 workflow 模板"""
        try:
            with open(template_path, 'r', encoding='utf-8') as f:
                workflow = json.load(f)
            return workflow
        except Exception as e:
            logger.error(f"Failed to load workflow template: {e}")
            raise
    
    async def get_all_history(self) -> Dict[str, Any]:
        """
        获取所有历史任务
        
        Returns:
            {
                "success": bool,
                "tasks": list of {
                    "task_id": str,
                    "status": "completed",
                    "has_result": bool,
                    "outputs": dict (if has_result)
                }
            }
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/history")
                response.raise_for_status()
                history = response.json()
                
                tasks = []
                for prompt_id, task_info in history.items():
                    outputs = task_info.get("outputs", {})
                    has_result = bool(outputs)
                    
                    tasks.append({
                        "task_id": prompt_id,
                        "status": "completed",
                        "has_result": has_result,
                        "outputs": outputs if has_result else {}
                    })
                
                logger.info(f"Retrieved {len(tasks)} tasks from history")
                
                return {
                    "success": True,
                    "tasks": tasks
                }
                
        except Exception as e:
            logger.error(f"Failed to get all history: {e}")
            return {
                "success": False,
                "error": str(e),
                "tasks": []
            }
    
    async def get_queue_info(self) -> Dict[str, Any]:
        """
        获取队列详细信息
        
        Returns:
            {
                "success": bool,
                "running_count": int,
                "pending_count": int,
                "running_tasks": list of {queue_number, prompt_id},
                "pending_tasks": list of {queue_number, prompt_id, position},
                "position_map": dict {prompt_id: position}
            }
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.get(f"{self.base_url}/queue")
                response.raise_for_status()
                queue_info = response.json()
                
                running = queue_info.get("queue_running", [])
                pending = queue_info.get("queue_pending", [])
                
                # 建立任务位置映射
                position_map = {}
                for idx, item in enumerate(pending):
                    prompt_id = item[1] if len(item) > 1 else None
                    if prompt_id:
                        position_map[prompt_id] = idx + 1  # 从 1 开始计数
                
                running_tasks = [
                    {
                        "queue_number": item[0],
                        "prompt_id": item[1] if len(item) > 1 else None
                    }
                    for item in running
                ]
                
                pending_tasks = [
                    {
                        "queue_number": item[0],
                        "prompt_id": item[1] if len(item) > 1 else None,
                        "position": idx + 1
                    }
                    for idx, item in enumerate(pending)
                ]
                
                return {
                    "success": True,
                    "running_count": len(running),
                    "pending_count": len(pending),
                    "running_tasks": running_tasks,
                    "pending_tasks": pending_tasks,
                    "position_map": position_map
                }
                
        except Exception as e:
            logger.error(f"Failed to get queue info: {e}")
            return {
                "success": False,
                "error": str(e),
                "running_count": 0,
                "pending_count": 0,
                "running_tasks": [],
                "pending_tasks": [],
                "position_map": {}
            }
