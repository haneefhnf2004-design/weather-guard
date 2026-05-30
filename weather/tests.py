from unittest.mock import MagicMock, patch

from django.test import TestCase

from weather.api_clients import ExternalAPIClient, ExternalAPIError


class ExternalAPIClientGetTest(TestCase):
    """Unit tests for ExternalAPIClient.get()"""

    def setUp(self):
        self.client_obj = ExternalAPIClient()

    # ------------------------------------------------------------------
    # Success path
    # ------------------------------------------------------------------

    @patch("weather.api_clients.requests.get")
    def test_get_returns_json_on_success(self, mock_get):
        """A 200 response returns the parsed JSON body."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {"temp": 22}
        mock_get.return_value = mock_response

        result = self.client_obj.get("https://example.com/api", params={"q": "London"})

        self.assertEqual(result, {"temp": 22})
        mock_get.assert_called_once_with(
            "https://example.com/api", params={"q": "London"}, timeout=10
        )

    @patch("weather.api_clients.requests.get")
    def test_get_uses_custom_timeout(self, mock_get):
        """The timeout parameter is forwarded to requests.get."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_get.return_value = mock_response

        self.client_obj.get("https://example.com/api", timeout=5)

        _, kwargs = mock_get.call_args
        self.assertEqual(kwargs["timeout"], 5)

    # ------------------------------------------------------------------
    # Error path – HTTP errors
    # ------------------------------------------------------------------

    @patch("weather.api_clients.requests.get")
    def test_get_raises_on_404(self, mock_get):
        """A 404 response raises ExternalAPIError with the correct status_code."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_response.text = "Not Found"
        mock_get.return_value = mock_response

        with self.assertRaises(ExternalAPIError) as ctx:
            self.client_obj.get("https://example.com/api")

        self.assertEqual(ctx.exception.status_code, 404)
        self.assertIn("404", str(ctx.exception))

    @patch("weather.api_clients.requests.get")
    def test_get_raises_on_500(self, mock_get):
        """A 500 response raises ExternalAPIError with status_code 500."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.text = "Internal Server Error"
        mock_get.return_value = mock_response

        with self.assertRaises(ExternalAPIError) as ctx:
            self.client_obj.get("https://example.com/api")

        self.assertEqual(ctx.exception.status_code, 500)

    # ------------------------------------------------------------------
    # Error path – network errors
    # ------------------------------------------------------------------

    @patch("weather.api_clients.requests.get")
    def test_get_raises_on_connection_error(self, mock_get):
        """A requests.ConnectionError raises ExternalAPIError with status_code 0."""
        import requests as req_lib

        mock_get.side_effect = req_lib.exceptions.ConnectionError("refused")

        with self.assertRaises(ExternalAPIError) as ctx:
            self.client_obj.get("https://example.com/api")

        self.assertEqual(ctx.exception.status_code, 0)

    @patch("weather.api_clients.requests.get")
    def test_get_raises_on_timeout(self, mock_get):
        """A requests.Timeout raises ExternalAPIError with status_code 0."""
        import requests as req_lib

        mock_get.side_effect = req_lib.exceptions.Timeout("timed out")

        with self.assertRaises(ExternalAPIError) as ctx:
            self.client_obj.get("https://example.com/api")

        self.assertEqual(ctx.exception.status_code, 0)

    # ------------------------------------------------------------------
    # Logging
    # ------------------------------------------------------------------

    @patch("weather.api_clients.requests.get")
    def test_log_request_called_on_success(self, mock_get):
        """_log_request is called with the URL, status code, and a positive latency."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {}
        mock_get.return_value = mock_response

        with patch.object(self.client_obj, "_log_request") as mock_log:
            self.client_obj.get("https://example.com/api")
            mock_log.assert_called_once()
            args = mock_log.call_args[0]
            self.assertEqual(args[0], "https://example.com/api")
            self.assertEqual(args[1], 200)
            self.assertGreaterEqual(args[2], 0)  # latency_ms >= 0

    @patch("weather.api_clients.requests.get")
    def test_log_request_called_on_network_error(self, mock_get):
        """_log_request is called with status_code=0 on network failure."""
        import requests as req_lib

        mock_get.side_effect = req_lib.exceptions.RequestException("fail")

        with patch.object(self.client_obj, "_log_request") as mock_log:
            with self.assertRaises(ExternalAPIError):
                self.client_obj.get("https://example.com/api")
            mock_log.assert_called_once()
            args = mock_log.call_args[0]
            self.assertEqual(args[1], 0)  # status_code == 0

    # ------------------------------------------------------------------
    # ExternalAPIError attributes
    # ------------------------------------------------------------------

    def test_external_api_error_attributes(self):
        """ExternalAPIError stores message and status_code correctly."""
        err = ExternalAPIError("something went wrong", status_code=503)
        self.assertEqual(err.message, "something went wrong")
        self.assertEqual(err.status_code, 503)
        self.assertEqual(str(err), "something went wrong")

    def test_external_api_error_default_status_code(self):
        """ExternalAPIError defaults status_code to 0."""
        err = ExternalAPIError("network failure")
        self.assertEqual(err.status_code, 0)
