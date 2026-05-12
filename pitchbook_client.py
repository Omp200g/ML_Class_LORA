"""Simple reusable client for PitchBook's API.

PitchBook API access requires a licensed API key. Set it in your environment:

    export PITCHBOOK_API_KEY="your_api_key_here"

Endpoint paths in the example methods are placeholders. Replace them with the
official endpoint paths from your licensed PitchBook API documentation.
"""

from __future__ import annotations

import json
import os

from typing import Any, Dict, Optional

import requests


# Optional .env support. The client still works if python-dotenv is not installed.
try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is optional.
    load_dotenv = None

if load_dotenv:
    load_dotenv()


class PitchBookClientError(Exception):
    """Raised when the PitchBook client cannot complete a request."""


class PitchBookClient:
    """Small API client for authenticated PitchBook GET requests."""

    DEFAULT_BASE_URL = "https://api.pitchbook.com"

    HTTP_ERROR_MESSAGES = {
        400: "Bad request. Check the endpoint path and query parameters.",
        401: "Unauthorized. Check that PITCHBOOK_API_KEY is valid.",
        403: "Forbidden. Your API key may not have access to this resource.",
        404: "Not found. Check the endpoint path or resource ID.",
        429: "Rate limited. Wait before retrying the request.",
        500: "PitchBook server error. Try again later.",
    }

    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout: int = 30) -> None:
        """Initialize the client using PITCHBOOK_API_KEY from the environment."""
        self.api_key = os.getenv("PITCHBOOK_API_KEY")
        if not self.api_key:
            raise PitchBookClientError(
                "Missing API key. Set the PITCHBOOK_API_KEY environment variable."
            )

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def _headers(self) -> Dict[str, str]:
        """Build headers required by PitchBook's API."""
        return {
            "Authorization": f"PB-Token {self.api_key}",
            "Accept": "application/json",
        }

    def get(
        self,
        endpoint_path: str,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Make an authenticated GET request and return parsed JSON data."""
        url = f"{self.base_url}/{endpoint_path.lstrip('/')}"

        try:
            response = requests.get(
                url,
                headers=self._headers(),
                params=params,
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise PitchBookClientError(f"Request failed: {exc}") from exc

        if not response.ok:
            self._raise_for_http_error(response)

        try:
            return response.json()
        except ValueError as exc:
            raise PitchBookClientError(
                f"Expected JSON response but received invalid JSON from {url}."
            ) from exc

    def _raise_for_http_error(self, response: requests.Response) -> None:
        """Raise a clear error for common HTTP failures."""
        status_code = response.status_code
        default_message = f"HTTP {status_code} error returned by PitchBook."
        message = self.HTTP_ERROR_MESSAGES.get(status_code, default_message)

        details = self._response_error_details(response)
        if details:
            message = f"{message} Details: {details}"

        raise PitchBookClientError(message)

    @staticmethod
    def _response_error_details(response: requests.Response) -> str:
        """Extract readable error details from a JSON or text response body."""
        try:
            body = response.json()
        except ValueError:
            return response.text.strip()

        if isinstance(body, dict):
            for key in ("message", "error", "detail", "description"):
                value = body.get(key)
                if value:
                    return str(value)
            return json.dumps(body)

        return str(body)

    def search_companies(self, query: str) -> Dict[str, Any]:
        """Search companies.

        Placeholder endpoint path. Replace "/api/v1/companies/search" with the
        official PitchBook company search endpoint from your licensed API docs.
        """
        return self.get(
            "/api/v1/companies/search",
            params={"query": query},
        )

    def get_company(self, company_id: str) -> Dict[str, Any]:
        """Get company details by company ID.

        Placeholder endpoint path. Replace "/api/v1/companies/{company_id}" with
        the official PitchBook company detail endpoint from your licensed API docs.
        """
        return self.get(f"/api/v1/companies/{company_id}")

    def get_deals(self, company_id: str) -> Dict[str, Any]:
        """Get deals associated with a company.

        Placeholder endpoint path. Replace this path with the official PitchBook
        deals endpoint from your licensed API docs.
        """
        return self.get(f"/api/v1/companies/{company_id}/deals")


if __name__ == "__main__":
    client = PitchBookClient()

    # Replace the query and placeholder endpoint paths with values supported by
    # your licensed PitchBook API documentation.
    result = client.search_companies("OpenAI")
    print(json.dumps(result, indent=2, sort_keys=True))


# requirements.txt snippet:
# requests
# python-dotenv
