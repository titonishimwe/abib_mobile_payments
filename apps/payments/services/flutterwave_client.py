import requests

from django.conf import settings

from .exceptions import (
    FlutterwaveAuthenticationError,
    FlutterwaveAPIError,
    FlutterwaveConnectionError,
    FlutterwaveTimeoutError,
    FlutterwaveInvalidResponseError,
)




class FlutterwaveClient:
    """
    Low-level client for communicating with Flutterwave API v3.
    """

    def __init__(self):
        self.base_url = settings.FLW_API_BASE_URL.rstrip("/")
        self.secret_key = settings.FLW_SECRET_KEY
        self.timeout = settings.FLW_API_TIMEOUT

        if not self.secret_key:
            raise FlutterwaveAuthenticationError(
                "Flutterwave secret key is not configured."
            )

        self.session = requests.Session()

        self.session.headers.update({
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    def get(self, endpoint):
        """
        Send an authenticated GET request to Flutterwave.
        """

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.get(
                url,
                timeout=self.timeout,
            )

        except requests.Timeout as exc:
            raise FlutterwaveTimeoutError(
                "Flutterwave request timed out."
            ) from exc

        except requests.ConnectionError as exc:
            raise FlutterwaveConnectionError(
                "Could not connect to Flutterwave."
            ) from exc

        try:
            data = response.json()

        except ValueError as exc:
            raise FlutterwaveInvalidResponseError(
                "Flutterwave returned an invalid JSON response."
            ) from exc

        if response.status_code == 401:
            raise FlutterwaveAuthenticationError(
                "Flutterwave rejected the API credentials."
            )

        if not response.ok:
            message = data.get(
                "message",
                "Flutterwave API request failed."
            )

            raise FlutterwaveAPIError(
                message=message,
                status_code=response.status_code,
                response_data=data,
            )

        return data



    def post(self, endpoint, payload):
        """
        Send an authenticated POST request to Flutterwave.
        """

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.post(
                url,
                json=payload,
                timeout=self.timeout,
            )

        except requests.Timeout as exc:
            raise FlutterwaveTimeoutError(
                "Flutterwave request timed out."
            ) from exc

        except requests.ConnectionError as exc:
            raise FlutterwaveConnectionError(
                "Could not connect to Flutterwave."
            ) from exc

        try:
            data = response.json()

        except ValueError as exc:
            raise FlutterwaveInvalidResponseError(
                "Flutterwave returned an invalid JSON response."
            ) from exc

        if response.status_code == 401:
            raise FlutterwaveAuthenticationError(
                "Flutterwave rejected the API credentials."
            )

        if not response.ok:
            message = data.get(
                "message",
                "Flutterwave API request failed."
            )

            raise FlutterwaveAPIError(
                message=message,
                status_code=response.status_code,
                response_data=data,
            )

        return data
