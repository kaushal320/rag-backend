from groq import Groq

from app.config import settings

client = Groq(api_key=settings.groq_api_key)
Message = dict[str, str]


def complete(messages: list[Message], json_mode: bool = False) -> str:
    extra = {"response_format": {"type": "json_object"}} if json_mode else {}
    response = client.chat.completions.create(
        model=settings.llm_model, messages=messages, temperature=0, **extra
    )
    return response.choices[0].message.content or ""
