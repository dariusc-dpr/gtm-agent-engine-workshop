import os
import unittest

os.environ.setdefault("OPENAI_API_KEY", "test-key")
os.environ["LANGSMITH_TRACING"] = "false"

from gtm_agent import data_service
from gtm_agent.gtm_agent import build_prospect_profile


class UpdateProspectInfoTest(unittest.TestCase):
    def setUp(self):
        self.original_tech_stack = list(data_service.PROSPECTS["LEAD-71001"]["tech_stack"])
        data_service._PROFILES.pop("LEAD-71001", None)

    def tearDown(self):
        data_service.PROSPECTS["LEAD-71001"]["tech_stack"] = self.original_tech_stack
        data_service._PROFILES.pop("LEAD-71001", None)

    def test_update_persists_and_invalidates_profile(self):
        initial_profile = build_prospect_profile.invoke("LEAD-71001")
        result = data_service.update_prospect_info("LEAD-71001", "Kafka")
        duplicate_result = data_service.update_prospect_info("LEAD-71001", "Kafka")
        refreshed_profile = build_prospect_profile.invoke("LEAD-71001")

        self.assertEqual(result, duplicate_result)
        self.assertEqual(data_service.fetch_tech_stack("LEAD-71001").count("Kafka"), 1)
        self.assertIn("Kafka", refreshed_profile["prospect_profile"]["tech_stack"])
        self.assertIsNot(initial_profile["prospect_profile"], refreshed_profile["prospect_profile"])
