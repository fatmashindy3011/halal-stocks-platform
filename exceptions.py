"""Application-specific exceptions. All inherit from AppError so Flask can catch them centrally."""


class AppError(Exception):
    """Base exception for all application errors."""


class InvalidInputError(AppError):
    """Invalid user input (ticker symbol, quantity, username, etc.)."""


class StockNotFoundError(AppError):
    """Requested stock or crypto ticker was not found."""


class MarketDataError(AppError):
    """Failed to fetch live data from Yahoo Finance."""


class NotHalalError(AppError):
    """Attempted to buy an asset that is not Shariah-compliant."""


class InsufficientFundsError(AppError):
    """Insufficient cash balance (margin trading is prohibited)."""


class InsufficientSharesError(AppError):
    """Attempted to sell more shares than owned (short selling is prohibited)."""


class AuthError(AppError):
    """Authentication or authorization error."""


class DatabaseError(AppError):
    """Database connection or query error."""
