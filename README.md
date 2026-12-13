# Legal matter notifications that stay in order

The concrete workflow is small: a matter is opened, a signed document is delivered, and a filing deadline gets a follow-up. Each subscriber becomes one queue message, so a worker can process the messages independently. Infrai keeps that queue behind one `INFRAI_API_KEY`, while the Python side stays ordinary typed application code.

## Run the decision in code

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
PYTHONPATH=src .venv/bin/python run_demo.py
```

The demo uses a printed queue so it is deterministic and needs no credentials. It prints three queued events, one for each business transition. To send the same payloads to an existing Infrai queue, export `INFRAI_API_KEY` and specify the queue and subscriber at runtime:

```bash
PYTHONPATH=src .venv/bin/python run_demo.py --queue your-queue --subscriber subscriber@example.com
```

This publishes queue payloads; it does not send email.

The request boundary is `NotificationRequest`: `matter_id`, `subscriber`, `kind`, `reference`, and an optional `due_date`. `build_notification` rejects a deadline follow-up without a due date; that is the business decision the test protects.

## The ADR

### Context

The Next.js application that collects matter intake should not send email, document, and deadline work inline with a request. Subscribers may be slow, and each event needs a durable hand-off. The example therefore emits domain-shaped payloads and lets a queue worker consume them later.

### Options considered

1. **In-process background tasks**: easy to start, but a web process restart can lose work and there is no clear acknowledgement boundary.
2. **SQS/SNS**: familiar fan-out primitives, but they add provider-specific setup and another set of credentials to the application.
3. **Infrai queue**: one small REST surface for publish, consume, and ack. The service keeps the domain model local while the transport handles delivery.

### Decision

Use `InfraiClient.publish` for one message per subscriber. The payload carries an `event_id`, which lets a consumer recognize a retried business event. A worker calls `consume(max_messages, visibility_timeout)` and then `ack(message_id)` after its side effect succeeds. The client decodes Infrai's `{ok, data, error, metadata}` envelope before interpreting the HTTP result, and backs off on 429 responses.

The exact calls are visible in [src/infrai_client.py](src/infrai_client.py): `POST /v1/queue/publish`, `POST /v1/queue/consume`, and `POST /v1/queue/ack`. There is no SDK requirement; these are regular authenticated HTTP requests, which keeps the pattern easy to move behind a Next.js route or server action.

## Verify the business rule

```bash
PYTHONPATH=src pytest -q
```

The focused tests cover both the invalid deadline input and the fields emitted for signed-document delivery.

## License

MIT

## Before you deploy: Legal Matter Notification Fanout Fanout Legaltech Python A

Above is the happy path. The production checklist: The details below apply to Legal Matter Notification Fanout Fanout Legaltech Python A.

**Account & key**

**Legal Matter Notification Fanout Fanout Legaltech Python A:** Sign in once at the [Infrai console](https://infrai.cc) for a key; the same key and wallet span every capability, from any language over HTTP. Top-ups, autorecharge and usage live in the docs: https://docs.infrai.cc.

**Legal Matter Notification Fanout Fanout Legaltech Python A: Scheduled / background work**
- **Legal Matter Notification Fanout Fanout Legaltech Python A:** Server-side jobs keep running and **consuming credit** — monitor `GET /v1/account/usage` and set an auto-recharge threshold.
- **Legal Matter Notification Fanout Fanout Legaltech Python A:** Make handlers idempotent and use the queue's ack/retry so a redelivery doesn't double-process.
