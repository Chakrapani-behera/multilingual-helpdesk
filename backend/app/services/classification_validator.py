import json

from app.services.classification_config import (
    ALLOWED_LANGUAGES,
    ALLOWED_SCRIPTS,
    ALLOWED_CATEGORIES,
    ALLOWED_URGENCIES,
    LANGUAGE_MAPPING,
    VALID_LANGUAGE_SCRIPTS,
    CATEGORY_TO_QUEUE,
    CONFIDENCE_THRESHOLD
)


def validate_classification(content: str) -> dict:

    if not content:
        raise ValueError("Empty classification response")

    # Convert JSON string into Python dictionary.
    try:
        result = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("Invalid JSON response") from exc

    if not isinstance(result, dict):
        raise ValueError("Classification response must be a JSON object")

    # Check required fields.
    required_fields = [
        "language",
        "script",
        "category",
        "urgency",
        "confidence"
    ]

    for field in required_fields:
        if field not in result:
            raise ValueError(f"Missing required field: {field}")

    # Normalize language.
    language = result["language"]

    if not isinstance(language, str):
        raise ValueError("Language must be a string")

    language = LANGUAGE_MAPPING.get(language.strip().lower())

    if language not in ALLOWED_LANGUAGES:
        raise ValueError("Invalid language")

    result["language"] = language

    # Normalize and validate script.
    script = result["script"]

    if not isinstance(script, str):
        raise ValueError("Script must be a string")

    script = script.strip().lower()

    if script not in ALLOWED_SCRIPTS:
        raise ValueError("Invalid script")

    result["script"] = script

    # Normalize and validate category.
    category = result["category"]

    if not isinstance(category, str):
        raise ValueError("Category must be a string")

    category = category.strip().lower()

    if category not in ALLOWED_CATEGORIES:
        raise ValueError("Invalid category")

    result["category"] = category

    # Normalize and validate urgency.
    urgency = result["urgency"]

    if not isinstance(urgency, str):
        raise ValueError("Urgency must be a string")

    urgency = urgency.strip().lower()

    if urgency not in ALLOWED_URGENCIES:
        raise ValueError("Invalid urgency")

    result["urgency"] = urgency

    # Validate language and script combination.
    if script not in VALID_LANGUAGE_SCRIPTS[language]:
        raise ValueError(
            "Language and script combination is invalid"
        )

    # Validate confidence.
    confidence = result["confidence"]

    # bool is a subclass of int in Python.
    # Reject it before converting to float.
    if isinstance(confidence, bool):
        raise ValueError("Confidence must be a number")

    try:
        confidence = float(confidence)
    except (TypeError, ValueError):
        raise ValueError("Confidence must be a valid number")

    if not 0 <= confidence <= 1:
        raise ValueError("Confidence must be between 0 and 1")

    result["confidence"] = confidence

    # Assign queue based on category.
    queue = CATEGORY_TO_QUEUE[category]

    # Low-confidence predictions require manual triage.
    needs_triage = confidence < CONFIDENCE_THRESHOLD

    if needs_triage:
        queue = "triage"

    result["queue"] = queue
    result["needs_triage"] = needs_triage

    return result