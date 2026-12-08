import json
from datetime import date

from pydantic import ValidationError

from app.db import Booking, SessionLocal
from app.schemas import BookingDetails, ChatResponse
from app.services import llm, memory

FIELDS = ("name", "email", "date", "time")

PROMPT = """Today is {today}. Decide whether the latest user message is about booking
an interview (starting one, giving details, or correcting them).
Details collected so far: {draft}
Reply only with JSON:
{{"is_booking": bool, "cancel": bool, "name": str|null, "email": str|null,
"date": "YYYY-MM-DD"|null, "time": "HH:MM"|null}}
Never invent values. A question about the documents is not a booking message."""


def handle_booking(
    session_id: str, message: str, history: list[llm.Message]
) -> ChatResponse | None:
    """Return a reply for booking messages, or None so that RAG handles it."""
    draft = memory.get_draft(session_id)
    system = PROMPT.format(today=date.today().strftime("%A %Y-%m-%d"), draft=draft)
    raw = llm.complete(
        [{"role": "system", "content": system}, *history,
         {"role": "user", "content": message}],
        json_mode=True,
    )
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        return None
    if not data.get("is_booking"):
        return None
    if data.get("cancel"):
        memory.clear_draft(session_id)
        return ChatResponse(answer="Okay, I cancelled the booking request.")

    draft.update({f: str(data[f]) for f in FIELDS if data.get(f)})
    if draft:
        memory.save_draft(session_id, draft)
    missing = [f for f in FIELDS if f not in draft]
    if missing:
        return ChatResponse(answer=f"Please share your {', '.join(missing)}.")

    try:
        details = BookingDetails(**draft)
    except ValidationError as exc:
        bad = ", ".join(str(e["loc"][0]) for e in exc.errors())
        return ChatResponse(answer=f"Please provide a valid {bad}.")
    if details.date < date.today():
        return ChatResponse(answer="That date has passed. Please choose another.")

    row = Booking(
        session_id=session_id, name=details.name, email=details.email,
        date=details.date.isoformat(), time=details.time.strftime("%H:%M"),
    )
    with SessionLocal() as db:
        db.add(row)
        db.commit()
    memory.clear_draft(session_id)
    return ChatResponse(
        answer=f"Interview booked for {row.name} on {row.date} at {row.time}.",
        booking_id=row.id,
    )
