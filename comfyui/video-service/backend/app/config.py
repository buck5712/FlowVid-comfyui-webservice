"""
Configuration settings
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""
    
    # ComfyUI (使用 comfyui-dev, port 8188)
    comfyui_url: str = "http://localhost:8188"  # 內部API調用URL（container內使用container名稱，會被環境變數覆蓋）
    comfyui_public_url: str = "http://192.168.7.212:8188"  # 外部訪問URL（給前端瀏覽器使用）
    comfyui_ws_url: str = "ws://192.168.7.212:8188/ws"  # WebSocket URL（如果需要）
    
    # API (使用 port 8097 避免與原服務衝突)
    api_host: str = "0.0.0.0"
    api_port: int = 8097
    debug: bool = True
    
    # File Storage (獨立目錄)
    upload_dir: str = "/tmp/comfyui-videos-ovi"
    temp_dir: str = "/tmp/comfyui-temp-ovi"
    max_file_size: int = 524288000  # 500MB
    
    # ComfyUI Directories (can be overridden by environment variables)
    comfyui_input_dir: str = "/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/input"
    comfyui_output_dir: str = "/home/buck.hsu@SUNSYS/comfyui/comfyui-engine/ComfyUI/output"
    
    # CORS
    allowed_origins: str = "http://localhost:8097,http://localhost:3000,http://localhost:8094"
    
    # Logging
    log_level: str = "INFO"

    # Database
    database_url: str = "postgresql://ovi_user:ovi_password@ovi-postgres:5432/ovi_db"

    # Keycloak
    keycloak_url: str = "http://ovi-keycloak:8080"
    keycloak_realm: str = "ovi-realm"
    keycloak_client_id: str = "ovi-backend"
    keycloak_client_secret: str = "GjrZt68Is43v1eD9gtXpRVd2EVLt73sO" # 如果是 Bearer-only 或 Confidential client 需要
    
    class Config:
        env_file = ".env"
        case_sensitive = False
    
    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse allowed origins as list"""
        return [origin.strip() for origin in self.allowed_origins.split(',')]


# Global settings instance
settings = Settings()
