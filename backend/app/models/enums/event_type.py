import enum


class EventType(str, enum.Enum):
    """Types of events recorded in ticket history."""

    CREATED = "CREATED"
    STATUS_CHANGED = "STATUS_CHANGED"
    PRIORITY_CHANGED = "PRIORITY_CHANGED"
    ASSIGNED = "ASSIGNED"
    COMMENT_ADDED = "COMMENT_ADDED"
    AI_PROCESSED = "AI_PROCESSED"
    SPAM_DETECTED = "SPAM_DETECTED"
