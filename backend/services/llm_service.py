import logging

from groq import (
    Groq,
    APIConnectionError,
    APIStatusError,
    RateLimitError
)

from backend.config import GROQ_API_KEY, GROQ_MODEL


logger = logging.getLogger(__name__)


def get_groq_client():

    if not GROQ_API_KEY:
        raise ValueError(
            "GROQ_API_KEY is missing. Add it to your .env file."
        )

    return Groq(
        api_key=GROQ_API_KEY,
        timeout=120.0,
        max_retries=2
    )


def generate_llm_response(
    prompt: str,
    max_tokens: int = 800
) -> str:

    if not prompt or not prompt.strip():
        raise ValueError("Prompt cannot be empty.")

    client = get_groq_client()

    logger.info(
        "Groq request: model=%s, prompt_characters=%s, max_tokens=%s",
        GROQ_MODEL,
        len(prompt),
        max_tokens
    )

    try:

        response = client.chat.completions.create(

            model=GROQ_MODEL,

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            max_completion_tokens=max_tokens

        )

        content = response.choices[0].message.content

        if not content or not content.strip():
            raise RuntimeError(
                "Groq returned an empty response."
            )

        return content.strip()

    except RateLimitError as error:

        logger.error(
            "Groq rate limit exceeded: status=%s, request_id=%s",
            error.status_code,
            getattr(error, "request_id", None)
        )

        raise

    except APIConnectionError:

        logger.exception(
            "Unable to establish connection with Groq."
        )

        raise

    except APIStatusError as error:

        logger.error(
            "Groq API failed: status=%s, code=%s, request_id=%s",
            error.status_code,
            getattr(error, "code", None),
            getattr(error, "request_id", None)
        )

        raise