from __future__ import annotations


class ClaimScanException(Exception):
    def __init__(self, message: str, status_code: int = 400):
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class NotFoundError(ClaimScanException):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(message, status_code=404)


class ValidationAppError(ClaimScanException):
    def __init__(self, message: str = "Validation failed"):
        super().__init__(message, status_code=422)


class OCRProcessingError(ClaimScanException):
    def __init__(self, message: str = "OCR processing failed"):
        super().__init__(message, status_code=422)


class AIExtractionError(ClaimScanException):
    def __init__(self, message: str = "AI extraction failed"):
        super().__init__(message, status_code=502)


class FileTooLargeError(ClaimScanException):
    def __init__(self, message: str = "File exceeds maximum allowed size"):
        super().__init__(message, status_code=413)


class UnsupportedFileTypeError(ClaimScanException):
    def __init__(self, message: str = "Unsupported file type"):
        super().__init__(message, status_code=415)
