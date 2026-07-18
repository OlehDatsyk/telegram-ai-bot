"""Application-wide custom exceptions.

Using dedicated exception types (instead of bare ``Exception``) keeps error
handling explicit and testable across layers.
"""


class AppError(Exception):
    """Base class for all application-specific errors."""


class ConfigurationError(AppError):
    """Raised when required configuration is missing or invalid."""


class AIServiceError(AppError):
    """Raised when the AI provider fails to return a usable response."""


class RepositoryError(AppError):
    """Raised when a data persistence operation fails."""


class TelegramDeliveryError(AppError):
    """Raised when a message cannot be delivered via Telegram."""


class NotAuthorizedError(AppError):
    """Raised when a user attempts an action they are not permitted to do."""
