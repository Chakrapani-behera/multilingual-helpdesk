import logging

from openai import APIConnectionError, APIStatusError, RateLimitError

from app.services.model_client import get_model_client
from app.services.classification_prompts import SYSTEM_PROMPT
from app.services.classification_validator import validate_classification

logger = logging.getLogger(__name__)


async def classify_ticket(message, db) -> dict:
    if not message or not message.strip():
        logger.warning("AI classification skipped: empty ticket message")
        raise ValueError("Ticket message cannot be empty")

    client = None

    try:
        client, model_name = get_model_client(db)

        logger.info(
            "AI classification started (model=%s)",
            model_name
        )

        response = await client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT
                },
                {
                    "role": "user",
                    "content": message
                }
            ],
            response_format={
                "type": "json_object"
            }
        )

        content = response.choices[0].message.content

        if not content:
            logger.warning("AI provider returned an empty classification response")
            raise ValueError("AI provider returned an empty response")

        result = validate_classification(content)

        logger.info(
            "AI classification completed: language=%s script=%s category=%s urgency=%s confidence=%s",
            result.get("language"),
            result.get("script"),
            result.get("category"),
            result.get("urgency"),
            result.get("confidence"),
        )

        return result

    except APIConnectionError:
        logger.error("AI provider connection failed during classification")
        raise

    except RateLimitError:
        logger.error("AI provider rate limit exceeded during classification")
        raise

    except APIStatusError as exc:
        logger.error(
            "AI provider returned HTTP %s during classification",
            exc.status_code
        )
        raise

    except (ValueError, KeyError) as exc:
        logger.warning("Invalid classification response: %s", exc)
        raise

    except Exception as exc:
        logger.error(
            "Unexpected classification error: %s",
            type(exc).__name__
        )
        raise

    finally:
        if client:
            await client.close()