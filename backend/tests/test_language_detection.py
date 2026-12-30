import json
import pytest

from app.services.classification_validator import validate_classification


def make_response(language, script, category="technical",
                  urgency="medium", confidence=0.95):
    return json.dumps({
        "language": language,
        "script": script,
        "category": category,
        "urgency": urgency,
        "confidence": confidence
    })


def test_english_latin():
    result = validate_classification(
        make_response("english", "latin")
    )

    assert result["language"] == "english"
    assert result["script"] == "latin"


def test_hindi_devanagari():
    result = validate_classification(
        make_response("hindi", "devanagari")
    )

    assert result["language"] == "hindi"
    assert result["script"] == "devanagari"


def test_bangla_bengali():
    result = validate_classification(
        make_response("bangla", "bengali")
    )

    assert result["language"] == "bangla"
    assert result["script"] == "bengali"


def test_romanized_hindi():
    result = validate_classification(
        make_response("hindi", "latin")
    )

    assert result["language"] == "hindi"
    assert result["script"] == "latin"


def test_romanized_bangla():
    result = validate_classification(
        make_response("bangla", "latin")
    )

    assert result["language"] == "bangla"
    assert result["script"] == "latin"


def test_invalid_language_script_combination():
    response = make_response("hindi", "bengali")

    with pytest.raises(ValueError, match="Language and script"):
        validate_classification(response)


def test_invalid_language():
    response = make_response("french", "latin")

    with pytest.raises(ValueError, match="Invalid language"):
        validate_classification(response)


def test_invalid_script():
    response = make_response("english", "arabic")

    with pytest.raises(ValueError, match="Invalid script"):
        validate_classification(response)


def test_invalid_json():
    with pytest.raises(ValueError, match="Invalid JSON"):
        validate_classification("not valid json")


def test_empty_response():
    with pytest.raises(ValueError, match="Empty classification"):
        validate_classification("")


def test_missing_required_field():
    response = json.dumps({
        "language": "english",
        "script": "latin"
    })

    with pytest.raises(ValueError, match="Missing required field"):
        validate_classification(response)


def test_confidence_out_of_range():
    response = make_response(
        "english", "latin", confidence=1.5
    )

    with pytest.raises(ValueError, match="between 0 and 1"):
        validate_classification(response)


def test_low_confidence_requires_triage():
    response = make_response(
        "english", "latin", confidence=0.40
    )

    result = validate_classification(response)

    assert result["needs_triage"] is True
    assert result["queue"] == "triage"


def test_high_confidence_does_not_require_triage():
    response = make_response(
        "english", "latin", confidence=0.95
    )

    result = validate_classification(response)

    assert result["needs_triage"] is False