"""
Configuration settings
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # ComfyUI
    comfyui_url: str = "http://localhost:8189"  # 內部API調用URL（container內使用container名稱，會被環境變數覆蓋）
    comfyui_public_url: str = "http://192.168.7.212:8189"  # 外部訪問URL（給前端瀏覽器使用）
    comfyui_ws_url: str = "ws://192.168.7.212:8189/ws"  # WebSocket URL（如果需要）
    
    # API
    api_host: str = "0.0.0.0"
    api_port: int = 8096
    debug: bool = True
    
    # File Storage
    upload_dir: str = "/tmp/comfyui-videos"
    temp_dir: str = "/tmp/comfyui-temp"
    max_file_size: int = 524288000  # 500MB
    
    # ComfyUI Directories (can be overridden by environment variables)
    comfyui_input_dir: str = "/home/buck.hsu@SUNSYS/comfyui_data/ComfyUI/input"
    comfyui_output_dir: str = "/home/buck.hsu@SUNSYS/comfyui_data/ComfyUI/output"
    
    # CORS
    allowed_origins: str = "http://localhost:8096,http://localhost:3000,http://localhost:8094"
    
    # Logging
    log_level: str = "INFO"
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse allowed origins as list"""
        return [origin.strip() for origin in self.allowed_origins.split(',')]


# Global settings instance
settings = Settings()

