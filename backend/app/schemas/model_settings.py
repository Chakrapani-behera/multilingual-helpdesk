from typing import Literal

from pydantic import BaseModel, Field, ConfigDict


class ModelEndpointUpdate(BaseModel):
    provider: Literal["groq", "openrouter", "nvidia_nim"] = "groq"

    model_name: str = Field(min_length=2, max_length=100)

    base_url: str | None = Field(
        default=None,
        max_length=500
    )

    api_key: str | None = Field(
        default=None,
        min_length=10
    )


class ModelEndpointResponse(BaseModel):
    id: int
    provider: str
    model_name: str
    base_url: str | None
    api_key_configured: bool
    is_active: bool

    model_config = ConfigDict(from_attributes=True)