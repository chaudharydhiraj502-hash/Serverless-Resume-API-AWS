import json
import os
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

class FakeDynamoResource:
    def __init__(self, item=None):
        self.item = item
        self.table_mock = Mock()
        self.table_mock.get_item.return_value = {"Item": item} if item else {}
    def Table(self, name):
        return self.table_mock

class ResumeApiTests(unittest.TestCase):
    def setUp(self):
        self.fake_resource = FakeDynamoResource({"PK":"RESUME","SK":"PERSONAL","data":{"full_name":"Test User"}})
        # Keep the real boto3 package importable because app.py imports one of
        # its submodules; only replace the DynamoDB resource factory.
        self.patch_boto = patch("boto3.resource", return_value=self.fake_resource)
        self.patch_boto.start()
        import importlib
        self.app = importlib.import_module("app")
        importlib.reload(self.app)
        self.addCleanup(self.patch_boto.stop)

    def test_personal_endpoint_returns_data(self):
        response = self.app.lambda_handler({"resource":"/personal"}, None)
        self.assertEqual(response["statusCode"], 200)
        self.assertEqual(json.loads(response["body"])["full_name"], "Test User")
        self.fake_resource.table_mock.get_item.assert_called_once()

    def test_unknown_endpoint_returns_404(self):
        response = self.app.lambda_handler({"resource":"/unknown"}, None)
        self.assertEqual(response["statusCode"], 404)

    def test_missing_data_returns_404(self):
        self.fake_resource.table_mock.get_item.return_value = {}
        response = self.app.lambda_handler({"resource":"/skills"}, None)
        self.assertEqual(response["statusCode"], 404)

if __name__ == "__main__":
    unittest.main()
