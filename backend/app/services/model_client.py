from groq import AsyncGroq

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.database.models import ModelEndpointSetting
from app.services.settings_encryption import decrypt_api_key


def get_model_client(db):
    setting = (
        db.query(ModelEndpointSetting)
        .filter(ModelEndpointSetting.is_active.is_(True))
        .order_by(
            ModelEndpointSetting.updated_at.desc(),
            ModelEndpointSetting.id.desc()
        )
        .first()
    )

    # Use database settings if configured.
    if setting:
        api_key = decrypt_api_key(setting.encrypted_api_key)
        model_name = setting.model_name
        base_url = setting.base_url

    # Otherwise, fall back to environment settings.
    else:
        api_key = GROQ_API_KEY
        model_name = GROQ_MODEL
        base_url = None

    if not api_key:
        raise ValueError("No AI API key is configured")

    client = AsyncGroq(
        api_key=api_key,
        **({"base_url": base_url} if base_url else {})
    )

    return client, model_name