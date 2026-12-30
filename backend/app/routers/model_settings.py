from fastapi import APIRouter, Depends, HTTPException
from groq import RateLimitError
from sqlalchemy.orm import Session
from app.services.model_client import get_model_client
from app.database.connection import get_db
from app.database.models import ModelEndpointSetting, User
import logging
logger = logging.getLogger(__name__)
from app.schemas.model_settings import (
    ModelEndpointUpdate,
    ModelEndpointResponse
)

from app.services.auth_service import get_admin_user
from app.services.settings_encryption import encrypt_api_key

from app.config import GROQ_MODEL


router = APIRouter(
    prefix="/api/admin/model-settings",
    tags=["Model Settings"]
)


@router.get("/", response_model=ModelEndpointResponse)
def get_model_settings(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    setting = db.query(ModelEndpointSetting).filter(
        ModelEndpointSetting.is_active.is_(True)
    ).first()

    if not setting:
        raise HTTPException(
            status_code=404,
            detail="Model settings not configured"
        )

    return {
        "id": setting.id,
        "provider": setting.provider,
        "model_name": setting.model_name,
        "base_url": setting.base_url,
        "api_key_configured": bool(setting.encrypted_api_key),
        "is_active": setting.is_active
    }


@router.put("/", response_model=ModelEndpointResponse)
def update_model_settings(
    data: ModelEndpointUpdate,
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    setting = db.query(ModelEndpointSetting).filter(
        ModelEndpointSetting.is_active.is_(True)
    ).first()

    if not setting:
        if not data.api_key:
            raise HTTPException(
                status_code=400,
                detail="API key is required for initial configuration"
            )

        setting = ModelEndpointSetting(
            provider=data.provider,
            model_name=data.model_name,
            base_url=data.base_url,
            encrypted_api_key=encrypt_api_key(data.api_key),
            updated_by=admin.id
        )

        db.add(setting)

    else:
        setting.provider = data.provider
        setting.model_name = data.model_name
        setting.base_url = data.base_url
        setting.updated_by = admin.id

        # Update the API key only if a new one was provided.
        if data.api_key:
            setting.encrypted_api_key = encrypt_api_key(
                data.api_key
            )

    db.commit()
    db.refresh(setting)

    return {
        "id": setting.id,
        "provider": setting.provider,
        "model_name": setting.model_name,
        "base_url": setting.base_url,
        "api_key_configured": bool(setting.encrypted_api_key),
        "is_active": setting.is_active
    }



@router.post("/test")
async def test_model_connection(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    try:
        client, model_name = get_model_client(db)

        try:
            await client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "user", "content": "Reply with only OK"}
                ],
                max_tokens=5
            )

            return {
                "success": True,
                "model": model_name,
                "message": "Model connection successful"
            }

        finally:
            await client.close()

    except RateLimitError:
        logger.exception("Groq rate limit reached")
        raise HTTPException(
            status_code=429,
            detail="Groq rate limit reached. Please try again later."
        )
    
    except Exception:
        logger.exception("Model connection test failed")
        raise HTTPException(
            status_code=502,
            detail="Model connection failed. Check backend logs."
        )