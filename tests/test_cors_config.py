import unittest
from unittest.mock import MagicMock, patch
import sys
import os

# Mock dependencies before importing main
mock_fastapi = MagicMock()
mock_cors = MagicMock()

sys.modules["fastapi"] = mock_fastapi
sys.modules["fastapi.middleware.cors"] = mock_cors
sys.modules["api"] = MagicMock()
sys.modules["api.events"] = MagicMock()
sys.modules["api.recommendations"] = MagicMock()

class TestCORSConfig(unittest.TestCase):
    def test_cors_middleware_registered(self):
        # Reset mocks
        mock_fastapi.FastAPI.return_value = MagicMock()

        # Import main
        if "main" in sys.modules:
            del sys.modules["main"]
        import main

        # Verify FastAPI was initialized
        mock_fastapi.FastAPI.assert_called_once()

        # Verify add_middleware was called with CORSMiddleware
        app = mock_fastapi.FastAPI.return_value

        # Check if add_middleware was called
        self.assertTrue(app.add_middleware.called)

        # Find the call to add_middleware with CORSMiddleware
        cors_call = None
        for call in app.add_middleware.call_args_list:
            if call[0][0] == mock_cors.CORSMiddleware:
                cors_call = call
                break

        self.assertIsNotNone(cors_call, "CORSMiddleware not added to app")

        # Verify arguments
        kwargs = cors_call[1]
        self.assertIn("allow_origins", kwargs)
        self.assertEqual(kwargs["allow_origins"], ["http://localhost:3000", "http://localhost:8000"])
        self.assertTrue(kwargs["allow_credentials"])
        self.assertEqual(kwargs["allow_methods"], ["*"])
        self.assertEqual(kwargs["allow_headers"], ["*"])

    @patch.dict(os.environ, {"ALLOWED_ORIGINS": "https://example.com,https://app.example.com"})
    def test_cors_origins_from_env(self):
        # Reset mocks
        mock_fastapi.FastAPI.return_value = MagicMock()

        # Import main
        if "main" in sys.modules:
            del sys.modules["main"]
        import main

        app = mock_fastapi.FastAPI.return_value

        # Find the call to add_middleware with CORSMiddleware
        cors_call = None
        for call in app.add_middleware.call_args_list:
            if call[0][0] == mock_cors.CORSMiddleware:
                cors_call = call
                break

        kwargs = cors_call[1]
        self.assertEqual(kwargs["allow_origins"], ["https://example.com", "https://app.example.com"])

if __name__ == "__main__":
    unittest.main()
