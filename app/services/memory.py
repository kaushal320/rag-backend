import json

import redis

from app.config import settings

r = redis.Redis.from_url(settings.redis_url, decode_responses=True)
TTL = 60 * 60 * 24


def get_history(session_id: str, limit: int = 10) -> list[dict[str, str]]:
    return [json.loads(m) for m in r.lrange(f"chat:{session_id}", -limit, -1)]


def add_turn(session_id: str, user: str, assistant: str) -> None:
    key = f"chat:{session_id}"
    r.rpush(
        key,
        json.dumps({"role": "user", "content": user}),
        json.dumps({"role": "assistant", "content": assistant}),
    )
    r.expire(key, TTL)


def get_draft(session_id: str) -> dict[str, str]:
    return r.hgetall(f"booking:{session_id}")


def save_draft(session_id: str, draft: dict[str, str]) -> None:
    r.hset(f"booking:{session_id}", mapping=draft)
    r.expire(f"booking:{session_id}", TTL)


def clear_draft(session_id: str) -> None:
    r.delete(f"booking:{session_id}")
