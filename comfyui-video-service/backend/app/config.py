"""
Configuration settings

所有預設值均可透過環境變數覆蓋（pydantic BaseSettings 機制）。
優先順序：環境變數 > .env 檔案 > 此處預設值

實際部署使用 docker-compose.yml 的 environment 區塊覆蓋。
"""
from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """Application settings"""

    # ---------------------------------------------------------------------------
    # ComfyUI Backend
    # ---------------------------------------------------------------------------
    # ⚠️ 重要: 使用 network alias 連接 ComfyUI Engine
    #
    #    Network: comfyui-engine_comfyui_network
    #    
    #    Production Engine (comfyui-prod-engine):
    #      - Network alias: comfyui-prod, comfyui-test (向後兼容)
    #      - 內部 port: 8188 / 外部 host port: 8190
    #    
    #    Dev Engine (comfyui-dev-engine):
    #      - Network alias: comfyui-dev
    #      - 內部 port: 8188 / 外部 host port: 8189
    #
    #    目前 video-service 使用 "comfyui-test" 連接到 Production Engine
    # ---------------------------------------------------------------------------
    comfyui_url: str = "http://comfyui-test:8188"        # Container 間通信（使用 network alias）
    comfyui_public_url: str = "http://localhost:8190"     # 外部訪問 URL（前端瀏覽器用，需在 .env 設定實際 IP）
    comfyui_ws_url: str = "ws://comfyui-test:8188/ws"    # WebSocket（使用 network alias）

    # ---------------------------------------------------------------------------
    # API Server
    # ---------------------------------------------------------------------------
    api_host: str = "0.0.0.0"
    api_port: int = 8096
    debug: bool = False

    # ---------------------------------------------------------------------------
    # File Storage
    # 注意: upload_dir / temp_dir 為 container 內臨時目錄，重啟後清空
    # ---------------------------------------------------------------------------
    upload_dir: str = "/tmp/comfyui-videos"
    temp_dir: str = "/tmp/comfyui-temp"
    max_file_size: int = 524288000  # 500MB

    # ---------------------------------------------------------------------------
    # ComfyUI Directories
    # 對應 docker-compose.yml 的 volume 掛載路徑
    # host: ${COMFYUI_DATA_DIR}/{input,output} (由 .env 設定)
    # container: /app/comfyui_{input,output}
    # ---------------------------------------------------------------------------
    comfyui_input_dir: str = "/app/comfyui_input"
    comfyui_output_dir: str = "/app/comfyui_output"

    # ---------------------------------------------------------------------------
    # CORS
    # ---------------------------------------------------------------------------
    allowed_origins: str = "http://localhost:8096,http://localhost:3000,http://localhost:8094"

    # ---------------------------------------------------------------------------
    # Logging
    # ---------------------------------------------------------------------------
    log_level: str = "INFO"

    # ---------------------------------------------------------------------------
    # Database
    # 歷史背景: 資料庫名稱 ovi_db 沿用自早期專案名稱 "Ovi"，功能上無影響
    # ---------------------------------------------------------------------------
    database_url: str = "postgresql://ovi_user:ovi_password@ovi-postgres:5432/ovi_db"

    # ---------------------------------------------------------------------------
    # Keycloak
    # 歷史背景: realm/client 名稱含 "ovi" 沿用自早期專案，功能上無影響
    # keycloak_client_secret 必須透過環境變數 KEYCLOAK_CLIENT_SECRET 注入，勿硬寫
    # ---------------------------------------------------------------------------
    keycloak_url: str = "http://ovi-keycloak:8080"
    keycloak_realm: str = "ovi-realm"
    keycloak_client_id: str = "ovi-backend"
    keycloak_client_secret: str = ""  # 必須透過環境變數 KEYCLOAK_CLIENT_SECRET 設定

    class Config:
        env_file = ".env"
        case_sensitive = False

    @property
    def allowed_origins_list(self) -> List[str]:
        """Parse allowed origins as list"""
        return [origin.strip() for origin in self.allowed_origins.split(',')]


# Global settings instance
settings = Settings()
