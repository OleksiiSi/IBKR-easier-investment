class SyncError(Exception):
    """Raised by portfolio services on failure. Carries plain data (message, HTTP
    status), not an HTTP response object — services must stay callable from
    non-HTTP entry points (Celery tasks, management commands), not just views.
    """

    def __init__(self, message: str, status: int):
        self.message = message
        self.status = status
        super().__init__(message)
