from openai import AsyncOpenAI

from app.config import GROQ_API_KEY, GROQ_MODEL
from app.database.models import ModelEndpointSetting
from app.services.settings_encryption import decrypt_api_key


PROVIDER_BASE_URLS = {
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    "nvidia_nim": "https://integrate.api.nvidia.com/v1",
}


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

    if setting:
        provider = setting.provider.lower().strip()
        api_key = decrypt_api_key(setting.encrypted_api_key)
        model_name = setting.model_name

        base_url = (
            setting.base_url
            or PROVIDER_BASE_URLS.get(provider)
        )

    else:
        provider = "groq"
        api_key = GROQ_API_KEY
        model_name = GROQ_MODEL
        base_url = PROVIDER_BASE_URLS["groq"]

    if provider not in PROVIDER_BASE_URLS:
        raise ValueError(f"Unsupported AI provider: {provider}")

    if not api_key:
        raise ValueError("No AI API key is configured")

    if not model_name:
        raise ValueError("No AI model is configured")

    client = AsyncOpenAI(
        api_key=api_key,
        base_url=base_url
    )

    return client, model_name