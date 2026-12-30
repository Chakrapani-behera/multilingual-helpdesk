import logging

from app.services.model_client import get_model_client

logger = logging.getLogger(__name__)


async def generate_reply(
    language: str,
    conversation: list[dict],
    db
) -> str:
    client = None

    try:
        client, model_name = get_model_client(db)

        language_names = {
            "english": "English",
            "hindi": "Hindi",
            "bangla": "Bangla"
        }

        target_language = language_names.get(
            language,
            "the customer's language"
        )

        conversation_text = "\n".join(
            f"{message['sender']}: {message['content']}"
            for message in conversation
        )

        system_prompt = f"""
You are a helpful customer support assistant.

Write a professional, polite, and concise reply to the customer.

Rules:
1. Reply in {target_language}.
2. Understand the customer's issue using the conversation.
3. Address the customer's concern directly.
4. Do not invent facts, actions, or promises.
5. If more information is needed, politely ask the customer.
6. Return only the reply text. Do not include explanations.
7. Never promise refunds, resolutions, or actions that have not been confirmed.
8. Do not invent transaction details or claim that an investigation has started.
9. Do not use placeholders such as [Customer Name] or [Your Name].
10. Do not include a signature unless explicitly requested.
"""

        logger.info(
            "AI reply generation started: language=%s messages=%s model=%s",
            language,
            len(conversation),
            model_name,
        )

        response = await client.chat.completions.create(
            model=model_name,
            messages=[
                {
                    "role": "system",
                    "content": system_prompt
                },
                {
                    "role": "user",
                    "content": (
                        "Draft a reply based on this conversation:\n\n"
                        + conversation_text
                    )
                }
            ]
        )

        draft = response.choices[0].message.content

        if not draft or not draft.strip():
            logger.warning("AI provider returned an empty reply draft")
            raise ValueError("AI provider returned an empty reply")

        logger.info(
            "AI reply generation completed: language=%s",
            language
        )

        return draft.strip()

    except Exception as exc:
        logger.error(
            "AI reply generation failed: %s",
            type(exc).__name__
        )
        raise

    finally:
        if client:
            await client.close()