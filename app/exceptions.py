class AIServiceError(Exception):   #custom exception to handle AIService error
    """Raised when AI analysis fails."""
    pass


class EventPersistenceError(Exception):
    """Raised when an operational event cannot be stored or retrieved."""
    pass


class AuditPersistenceError(Exception):
    """Raised when audit log storage cannot be written or read."""
    pass


class KnowledgeCatalogError(Exception):
    """Raised when the SOP knowledge catalog cannot be read."""
    pass


class AskCopilotError(Exception):
    """Raised when grounded Ops Copilot Q&A cannot be completed."""
    pass


class DashboardDataError(Exception):
    """Raised when persisted dashboard data cannot be read."""
    pass
