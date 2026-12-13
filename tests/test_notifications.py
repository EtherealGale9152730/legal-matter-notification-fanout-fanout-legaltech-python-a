import pytest

from legal_notifications import NotificationRequest, build_notification


def test_deadline_follow_up_requires_due_date():
    with pytest.raises(ValueError):
        build_notification(NotificationRequest("MAT-1", "client", "deadline_follow_up", "filing"))


def test_signed_document_contains_business_fields():
    result = build_notification(NotificationRequest("MAT-1", "client", "signed_document", "order.pdf"))
    assert result["kind"] == "signed_document"
    assert result["matter_id"] == "MAT-1"
    assert result["reference"] == "order.pdf"
