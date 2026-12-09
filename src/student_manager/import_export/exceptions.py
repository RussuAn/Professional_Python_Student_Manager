"""Application-specific exceptions with preserved cause information."""


class ApplicationError(Exception):
    """Base application exception."""


class ConfigurationError(ApplicationError):
    """Invalid or unreadable configuration."""


class DataError(ApplicationError):
    """Base class for import/export failures."""


class DataImportError(DataError):
    """Input file could not be read or parsed."""


class RecordValidationError(DataError):
    """One CSV row violates the student data contract."""

    def __init__(
        self,
        message: str,
        *,
        line_number: int | None = None,
        field: str | None = None,
    ) -> None:
        super().__init__(message)
        self.line_number = line_number
        self.field = field


class DataExportError(DataError):
    """Atomic output could not be completed."""
