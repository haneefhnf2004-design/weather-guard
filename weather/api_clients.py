"""
External API client base class for WeatherGuard.

Provides a reusable HTTP client with request logging and error handling
for all external API integrations (OpenWeatherMap, USGS, NASA FIRMS, GDACS, etc.).

Satisfies Requirements 10.5 (API request log) and 11.4 (API keys in env vars,
never exposed in source code or responses).
"""

import time

import requests


class ExternalAPIError(Exception):
    """
    Raised when an external API call fails.

    Attributes:
        message (str): Human-readable error description.
        status_code (int): HTTP status code, or 0 for network/connection errors.
    """

    def __init__(self, message: str, status_code: int = 0):
        super().__init__(message)
        self.message = message
        self.status_code = status_code

    def __str__(self):
        return self.message


class ExternalAPIClient:
    """
    Base class for all external API clients in WeatherGuard.

    Subclasses inherit the ``get()`` method which handles:
    - Timed HTTP GET requests via the ``requests`` library
    - Automatic request logging to ``APIRequestLog``
    - Uniform error handling via ``ExternalAPIError``

    Usage::

        class OpenWeatherClient(ExternalAPIClient):
            BASE_URL = "https://api.openweathermap.org/data/2.5"

            def get_current(self, city: str) -> dict:
                return self.get(
                    f"{self.BASE_URL}/weather",
                    params={"q": city, "appid": settings.OPENWEATHERMAP_API_KEY, "units": "metric"},
                )
    """

    def get(self, url: str, params: dict = None, timeout: int = 10) -> dict:
        """
        Perform an HTTP GET request and return the parsed JSON response.

        Args:
            url: The full URL to request.
            params: Optional query-string parameters dict.
            timeout: Request timeout in seconds (default 10).

        Returns:
            Parsed JSON response as a dict.

        Raises:
            ExternalAPIError: On non-2xx HTTP responses or network errors.
        """
        start_time = time.monotonic()

        try:
            response = requests.get(url, params=params, timeout=timeout)
        except requests.exceptions.RequestException as exc:
            # Network-level failure (DNS, connection refused, timeout, etc.)
            latency_ms = int((time.monotonic() - start_time) * 1000)
            self._log_request(url, 0, latency_ms)
            raise ExternalAPIError(
                f"Request to {url} failed: {exc}",
                status_code=0,
            ) from exc

        latency_ms = int((time.monotonic() - start_time) * 1000)
        self._log_request(url, response.status_code, latency_ms)

        if response.status_code >= 400:
            self._handle_error(response)

        return response.json()

    def _handle_error(self, response: requests.Response) -> None:
        """
        Raise an ``ExternalAPIError`` for a non-2xx response.

        Args:
            response: The ``requests.Response`` object with a 4xx or 5xx status.

        Raises:
            ExternalAPIError: Always raised with the HTTP status and truncated body.
        """
        raise ExternalAPIError(
            f"HTTP {response.status_code}: {response.text[:200]}",
            status_code=response.status_code,
        )

    def _log_request(self, url: str, status_code: int, latency_ms: int) -> None:
        """
        Write a record to ``APIRequestLog`` for the Admin Dashboard.

        Failures to write (e.g. DB unavailable) are silently swallowed so that
        a logging error never disrupts the calling service.

        Args:
            url: The endpoint URL that was requested.
            status_code: HTTP response status code, or 0 for network errors.
            latency_ms: Round-trip latency in milliseconds.
        """
        try:
            # Import here to avoid circular imports and to allow this module
            # to be imported before Django's app registry is fully loaded.
            from weather.models import APIRequestLog  # noqa: PLC0415

            APIRequestLog.objects.create(
                endpoint=url,
                method="GET",
                status_code=status_code,
                latency_ms=latency_ms,
                ip_address=None,
                user=None,
            )
        except Exception:  # noqa: BLE001
            # Never let a logging failure crash the caller.
            pass
