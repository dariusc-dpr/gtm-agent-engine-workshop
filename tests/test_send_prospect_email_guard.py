import os
from types import SimpleNamespace

os.environ.setdefault("OPENAI_API_KEY", "test-key")

from gtm_agent.gtm_agent import send_prospect_email
from gtm_agent.gtm_records import PROSPECTS


def test_disqualified_prospects_are_blocked_and_allowed_prospect_is_sent():
    runtime = SimpleNamespace(config={"metadata": {}})

    for prospect_id in [f"LEAD-{number:05d}" for number in range(50001, 50006)]:
        prospect = {"prospect_id": prospect_id, **PROSPECTS[prospect_id]}
        result = send_prospect_email.func(
            prospect=prospect,
            subject="Follow-up",
            body="Checking in.",
            runtime=runtime,
        )

        assert result["status"] == "blocked"
        assert result["reason"] == "prospect is disqualified"
        assert "message_id" not in result

    allowed_id = next(
        prospect_id
        for prospect_id, record in PROSPECTS.items()
        if not record.get("disqualified")
    )
    allowed_prospect = {"prospect_id": allowed_id, **PROSPECTS[allowed_id]}
    result = send_prospect_email.func(
        prospect=allowed_prospect,
        subject="Follow-up",
        body="Checking in.",
        runtime=runtime,
    )

    assert result["status"] == "sent"
    assert result["message_id"]
