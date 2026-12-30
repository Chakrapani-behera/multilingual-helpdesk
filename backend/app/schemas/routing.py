from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class RoutingRuleBase(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    rule_order: int = Field(gt=0)

    condition_type: Literal["category", "confidence", "all"]

    conditions: dict

    queue_id: int = Field(gt=0)

    set_urgency: Literal["low", "medium", "high"] | None = None

    @model_validator(mode="after")
    def validate_conditions(self):
        conditions = self.conditions

        if not conditions:
            raise ValueError("Conditions cannot be empty")

        if self.condition_type == "category":
            if set(conditions) != {"category"}:
                raise ValueError(
                    "Category rules require only a category condition"
                )

            if conditions["category"] not in {
                "security", "billing", "account", "technical", "other"
            }:
                raise ValueError("Invalid category")

        elif self.condition_type == "confidence":
            if not set(conditions).issubset({"min", "max"}):
                raise ValueError(
                    "Confidence rules support only min and max"
                )

            if not any(key in conditions for key in ("min", "max")):
                raise ValueError("Provide min or max confidence")

            for value in conditions.values():
                if not isinstance(value, (int, float)) or not 0 <= value <= 1:
                    raise ValueError("Confidence must be between 0 and 1")

            if (
                "min" in conditions
                and "max" in conditions
                and conditions["min"] > conditions["max"]
            ):
                raise ValueError("Minimum confidence cannot exceed maximum")

        elif self.condition_type == "all":
            allowed = {
                "category", "urgency", "language", "script",
                "confidence_min", "confidence_max"
            }

            if not set(conditions).issubset(allowed):
                raise ValueError("Unsupported combined condition")

            if "category" in conditions and conditions["category"] not in {
                "security", "billing", "account", "technical", "other"
            }:
                raise ValueError("Invalid category")

            if "urgency" in conditions and conditions["urgency"] not in {
                "low", "medium", "high"
            }:
                raise ValueError("Invalid urgency")

            if "language" in conditions and conditions["language"] not in {
                "english", "hindi", "bangla"
            }:
                raise ValueError("Invalid language")

            if "script" in conditions and conditions["script"] not in {
                "latin", "devanagari", "bengali"
            }:
                raise ValueError("Invalid script")

            for key in ("confidence_min", "confidence_max"):
                if key in conditions:
                    value = conditions[key]

                    if (
                        not isinstance(value, (int, float))
                        or not 0 <= value <= 1
                    ):
                        raise ValueError(
                            "Confidence must be between 0 and 1"
                        )

            if (
                "confidence_min" in conditions
                and "confidence_max" in conditions
                and conditions["confidence_min"] > conditions["confidence_max"]
            ):
                raise ValueError("Minimum confidence cannot exceed maximum")

        return self


class RoutingRuleCreate(RoutingRuleBase):
    pass


class RoutingRuleUpdate(RoutingRuleBase):
    pass


class RoutingRuleStatus(BaseModel):
    is_active: bool


class QueueSummary(BaseModel):
    id: int
    name: str

    model_config = ConfigDict(from_attributes=True)


class RoutingRuleResponse(RoutingRuleBase):
    id: int
    is_active: bool
    queue: QueueSummary

    model_config = ConfigDict(from_attributes=True)
    
    
class RoutingRulePartialUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        min_length=3,
        max_length=100
    )

    rule_order: int | None = Field(default=None, gt=0)

    condition_type: Literal[
        "category", "confidence", "all"
    ] | None = None

    conditions: dict | None = None

    queue_id: int | None = Field(default=None, gt=0)

    set_urgency: Literal[
        "low", "medium", "high"
    ] | None = None
    
