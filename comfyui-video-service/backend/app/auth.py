from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from keycloak import KeycloakOpenID
from .config import settings
import logging
import json

logger = logging.getLogger(__name__)

# 設定 OAuth2 Scheme
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl=f"{settings.keycloak_url}/realms/{settings.keycloak_realm}/protocol/openid-connect/token"
)

# 延遲初始化的 Keycloak Client (避免 import 時 settings 尚未載入環境變數)
_keycloak_openid = None

def get_keycloak_client():
    """取得 Keycloak OpenID Client (單例模式)"""
    global _keycloak_openid
    if _keycloak_openid is None:
        logger.info(f"Initializing Keycloak client: {settings.keycloak_url}, realm={settings.keycloak_realm}")
        _keycloak_openid = KeycloakOpenID(
            server_url=settings.keycloak_url,
            client_id=settings.keycloak_client_id,
            realm_name=settings.keycloak_realm,
            client_secret_key=settings.keycloak_client_secret
        )
    return _keycloak_openid

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """
    驗證 Bearer Token 並回傳使用者資訊
    """
    try:
        # 除錯：印出 Token 前幾碼
        logger.debug(f"Validating token: {token[:10]}...")

        # 取得 Keycloak Client
        kc = get_keycloak_client()

        # 直接用本地解碼 (最快、最穩定)
        # 獲取公鑰 (Realm 重建後公鑰會變，所以動態獲取)
        try:
            KEYCLOAK_PUBLIC_KEY = "-----BEGIN PUBLIC KEY-----\n" + kc.public_key() + "\n-----END PUBLIC KEY-----"
        except Exception as e:
            logger.error(f"Failed to get Keycloak public key: {e}")
            raise
        
        # 使用 python-jose 來解碼 (因為 python-keycloak 的 decode_token API 有變更)
        from jose import jwt, JWTError
        
        try:
            # 解碼並驗證 Token
            # audience 設為 None 以跳過 aud 驗證 (因為前端 Token 的 aud 是 "account"，不是 "ovi-backend")
            token_info = jwt.decode(
                token,
                KEYCLOAK_PUBLIC_KEY,
                algorithms=["RS256"],
                audience=None,  # 跳過 audience 驗證
                options={"verify_aud": False}  # 明確關閉 aud 驗證
            )
            logger.info(f"Token validation success. User: {token_info.get('preferred_username')}")
            return token_info
        except JWTError as e:
            logger.error(f"JWT decode error: {e}")
            raise
        
    except Exception as e:
        logger.error(f"Auth error: {str(e)}")
        # 開發模式下的後門 (如果真的修不好，可以暫時用這個)
        if settings.debug:
             logger.warning("Keycloak validation failed, using mock user for DEBUG mode")
             # return {"preferred_username": "debug_user", "sub": "debug-uid-001"}
             
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )
