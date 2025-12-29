from sqlalchemy import Column, Integer, String, Float, DateTime
from datetime import datetime
from .database import Base

class UsageLog(Base):
    __tablename__ = "usage_logs"

    id = Column(Integer, primary_key=True, index=True)
    
    # 使用者資訊 (從 Token 解析)
    user_uid = Column(String, index=True)      # 例如: bu_username
    
    # 任務資訊
    task_id = Column(String, index=True)       # ComfyUI 的 prompt_id
    service_name = Column(String, default="ovi-t2v")
    status = Column(String)                    # SUCCESS, FAILED
    
    # 統計數據
    video_duration = Column(Float, default=0.0)      # 影片長度 (秒)
    gpu_execution_time = Column(Float, default=0.0)  # GPU 執行耗時 (秒)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class DownloadLog(Base):
    __tablename__ = "download_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 使用者資訊
    user_uid = Column(String, index=True)
    
    # 任務與檔案資訊
    task_id = Column(String, index=True)
    filename = Column(String(500))
    service_name = Column(String(100))
    
    # 額外資訊
    ip_address = Column(String(50))
    user_agent = Column(String(500))
    
    # 時間戳記
    downloaded_at = Column(DateTime, default=datetime.utcnow, index=True)

