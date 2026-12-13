import argparse

from infrai_client import InfraiClient
from legal_notifications import NotificationRequest, fan_out


class PrintedQueue:
    def publish(self, payload):
        print(f"queued {payload['kind']} for {payload['subscriber']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Publish the three notification demo events.")
    parser.add_argument("--queue", help="Use this existing Infrai queue instead of printing locally")
    parser.add_argument("--subscriber", help="Subscriber address used in all demo payloads")
    args = parser.parse_args()
    if args.queue and not args.subscriber:
        parser.error("--subscriber is required with --queue")
    requests = [
        NotificationRequest("MAT-104", args.subscriber or "client@example.com", "matter_intake", "intake-form-7"),
        NotificationRequest("MAT-104", args.subscriber or "counsel@example.com", "signed_document", "signed-order.pdf"),
        NotificationRequest("MAT-104", args.subscriber or "client@example.com", "deadline_follow_up", "filing", "2026-10-01"),
    ]
    print(fan_out(requests, InfraiClient(queue=args.queue) if args.queue else PrintedQueue()))
