import json
from unittest.mock import MagicMock, patch

from django.test import Client, TestCase
from django.urls import reverse


class AskViewCSRFFreeTests(TestCase):
    def setUp(self) -> None:
        self.client = Client(enforce_csrf_checks=True)

    @patch("cyrus_ai.apps.api.views.Retriever")
    def test_post_valid_json_without_csrf_token_returns_ok(self, MockRetriever) -> None:
        mock_result = MagicMock(evidence=[], source="internal", confidence=1.0)
        MockRetriever.return_value.retrieve.return_value = mock_result
        response = self.client.post(
            reverse('api:ask'),
            data=json.dumps({'question': 'سلام'}),
            content_type='application/json',
        )
        self.assertEqual(response.status_code, 200)

    def test_post_invalid_json_without_csrf_token_returns_bad_request(self) -> None:
        response = self.client.post(
            reverse('api:ask'), data='not json', content_type='application/json'
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn('error', response.json())
