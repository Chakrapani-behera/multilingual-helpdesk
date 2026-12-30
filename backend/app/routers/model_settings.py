import logging

from fastapi import APIRouter, Depends, HTTPException
from openai import APIConnectionError, APIStatusError, RateLimitError
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import ModelEndpointSetting, User
from app.schemas.model_settings import (
    ModelEndpointUpdate,
    ModelEndpointResponse
)
from app.services.auth_service import get_admin_user
from app.services.model_client import get_model_client
from app.services.settings_encryption import encrypt_api_key

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/admin/model-settings",
    tags=["Model Settings"]
)


@router.get("/", response_model=ModelEndpointResponse)
def get_model_settings(
    db: Session = Depends(get_db),
    admin: User = Depends(get_admin_user)
):
    setting = (
        db.query(ModelEndpointSetting)
        .filter(ModelEndpointSetting.is_active.is_(True))
        .first()
    )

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
    setting = (
        db.query(ModelEndpointSetting)
        .filter(ModelEndpointSetting.is_active.is_(True))
        .first()
    )

    api_key = data.api_key.strip() if data.api_key else None

    if not setting:
        if not api_key:
            raise HTTPException(
                status_code=400,
                detail="API key is required for initial configuration"
            )

        setting = ModelEndpointSetting(
            provider=data.provider,
            model_name=data.model_name,
            base_url=data.base_url,
            encrypted_api_key=encrypt_api_key(api_key),
            updated_by=admin.id
        )

        db.add(setting)

    else:
        current_provider = setting.provider.lower().strip()

        if data.provider != current_provider and not api_key:
            raise HTTPException(
                status_code=400,
                detail="A new API key is required when switching providers"
            )

        setting.provider = data.provider
        setting.model_name = data.model_name
        setting.base_url = data.base_url
        setting.updated_by = admin.id

        if api_key:
            setting.encrypted_api_key = encrypt_api_key(api_key)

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
    client = None

    try:
        client, model_name = get_model_client(db)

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

    except RateLimitError:
        logger.exception("AI provider rate limit reached")
        raise HTTPException(
            status_code=429,
            detail="AI provider rate limit reached. Please try again later."
        )

    except APIConnectionError:
        logger.exception("AI provider connection failed")
        raise HTTPException(
            status_code=502,
            detail="Could not connect to the AI provider."
        )

    except APIStatusError as exc:
        logger.exception("AI provider returned HTTP %s", exc.status_code)
        raise HTTPException(
            status_code=502,
            detail=f"AI provider returned an error (HTTP {exc.status_code})."
        )

    except ValueError as exc:
        logger.warning("Model configuration error: %s", exc)
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    except Exception:
        logger.exception("Model connection test failed")
        raise HTTPException(
            status_code=502,
            detail="Model connection failed. Check backend logs."
        )

    finally:
        if client:
            await client.close()