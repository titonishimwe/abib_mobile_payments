class FlutterwaveError(Exception):
    """Base exception for Flutterwave errors."""


class FlutterwaveAuthenticationError(FlutterwaveError):
    """Raised when Flutterwave rejects our credentials."""


class FlutterwaveAPIError(FlutterwaveError):
    """Raised when Flutterwave returns an API error."""

    def __init__(self, message, status_code=None, response_data=None):
        self.status_code = status_code
        self.response_data = response_data
        super().__init__(message)


class FlutterwaveConnectionError(FlutterwaveError):
    """Raised when Django cannot connect to Flutterwave."""


class FlutterwaveTimeoutError(FlutterwaveError):
    """Raised when Flutterwave does not respond within the timeout."""


class FlutterwaveInvalidResponseError(FlutterwaveError):
    """Raised when Flutterwave returns an unreadable response."""