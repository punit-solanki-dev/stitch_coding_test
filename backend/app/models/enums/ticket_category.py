import enum


class TicketCategory(str, enum.Enum):
    """Predefined ticket categories for routing."""

    BILLING = "BILLING"
    TECHNICAL = "TECHNICAL"
    GENERAL = "GENERAL"
    ACCOUNT = "ACCOUNT"
    BUG_REPORT = "BUG_REPORT"
    FEATURE_REQUEST = "FEATURE_REQUEST"
