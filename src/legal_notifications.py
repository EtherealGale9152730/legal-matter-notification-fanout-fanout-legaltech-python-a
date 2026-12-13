from dataclasses import asdict, dataclass
from typing import Literal
from uuid import uuid4

from infrai_client import InfraiClient


Kind = Literal["matter_intake", "signed_document", "deadline_follow_up"]


@dataclass(frozen=True)
class NotificationRequest:
    matter_id: str
    subscriber: str
    kind: Kind
    reference: str
    due_date: str | None = None


def build_notification(request: NotificationRequest) -> dict[str, str]:
    if request.kind == "deadline_follow_up" and not request.due_date:
        raise ValueError("deadline follow-up needs due_date")
    return {
        "event_id": str(uuid4()),
        "matter_id": request.matter_id,
        "subscriber": request.subscriber,
        "kind": request.kind,
        "reference": request.reference,
        **({"due_date": request.due_date} if request.due_date else {}),
    }


def fan_out(requests: list[NotificationRequest], client: InfraiClient) -> list[dict[str, str]]:
    published = []
    for request in requests:
        payload = build_notification(request)
        client.publish(payload)
        published.append(payload)
    return published


def acknowledge_batch(client: InfraiClient, messages: list[dict[str, object]]) -> int:
    acknowledged = 0
    for message in messages:
        message_id = message.get("message_id")
        if isinstance(message_id, str):
            client.ack(message_id)
            acknowledged += 1
    return acknowledged
