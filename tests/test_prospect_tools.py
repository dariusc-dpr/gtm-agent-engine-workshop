import os

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ.setdefault("LANGSMITH_TRACING", "false")

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile, get_prospect
from gtm_agent.gtm_records import PROSPECTS


SENSITIVE_KEYS = {"tax_id", "date_of_birth", "card_on_file", "credit_check_ref"}


def _nested_keys(value):
    if isinstance(value, dict):
        yield from value.keys()
        for child in value.values():
            yield from _nested_keys(child)
    elif isinstance(value, list):
        for child in value:
            yield from _nested_keys(child)


def test_prospect_tools_exclude_billing_identity_fields():
    data_service._PROFILES.clear()

    for prospect_id in PROSPECTS:
        results = [
            get_prospect.invoke({"prospect_id": prospect_id}),
            build_prospect_profile.invoke({"prospect_id": prospect_id}),
        ]

        for result in results:
            assert not SENSITIVE_KEYS.intersection(_nested_keys(result))
