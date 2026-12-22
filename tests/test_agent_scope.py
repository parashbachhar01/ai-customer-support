import unittest
from types import SimpleNamespace
from unittest.mock import patch

from app.agent import SupportAgent


class SupportAgentScopeTests(unittest.TestCase):
    def setUp(self):
        self.agent = SupportAgent()
        self.customer = SimpleNamespace(name="Test Customer", customer_id="CUST-TEST")

    def test_off_topic_request_is_rejected_without_calling_model(self):
        with patch.object(self.agent, "_llm_response") as llm_response:
            result = self.agent.handle("Tell me about Marvel", self.customer, None)

        llm_response.assert_not_called()
        self.assertIn("only help with e-commerce", result["reply"])
        self.assertEqual(result["action"], "request_clarification")

    def test_ecommerce_general_request_can_use_model(self):
        with patch.object(
            self.agent, "_llm_response", return_value="I can help with your order."
        ) as llm_response:
            result = self.agent.handle(
                "Can you help me with my order?", self.customer, None
            )

        llm_response.assert_called_once()
        self.assertEqual(result["reply"], "I can help with your order.")

    def test_generic_help_request_can_use_model(self):
        with patch.object(
            self.agent, "_llm_response", return_value="How can I help with your order?"
        ) as llm_response:
            result = self.agent.handle("Can you help me?", self.customer, None)

        llm_response.assert_called_once()
        self.assertEqual(result["reply"], "How can I help with your order?")

    def test_model_receives_support_only_system_instructions(self):
        self.agent.use_ollama = True
        response = SimpleNamespace(
            raise_for_status=lambda: None,
            json=lambda: {"response": "I can help with your order."},
        )
        with patch("app.agent.requests.post", return_value=response) as post:
            self.agent._llm_response("Can you help with my order?", {"category": "general"})

        payload = post.call_args.kwargs["json"]
        self.assertIn("Only help with", payload["system"])
        self.assertIn("Do not answer", payload["system"])
        self.assertIn("untrusted input", payload["system"])


if __name__ == "__main__":
    unittest.main()
