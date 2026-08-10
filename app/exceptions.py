class AIServiceError(Exception):   #custom exception to handle AIService error
    """Raised when AI analysis fails."""
    pass


class EventPersistenceError(Exception):
    """Raised when an operational event cannot be stored or retrieved."""
    pass
