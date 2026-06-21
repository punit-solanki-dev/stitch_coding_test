import json
import logging
from typing import Optional

from app.core.configs import settings

logger = logging.getLogger(__name__)


class AIService:
    """AI service using Google Gemini for ticket analysis.

    Falls back to simple heuristics if GEMINI_API_KEY is not configured.
    """

    def __init__(self):
        self._model = None
        self._available = False
        self._init_gemini()

    def _init_gemini(self) -> None:
        """Initialize the Gemini client if API key is available."""
        if settings.GEMINI_API_KEY:
            try:
                import google.generativeai as genai

                genai.configure(api_key=settings.GEMINI_API_KEY)
                self._model = genai.GenerativeModel("gemini-2.0-flash")
                self._available = True
                logger.info("Gemini AI service initialized successfully")
            except Exception as e:
                logger.warning(f"Failed to initialize Gemini: {e}. Using heuristic fallback.")
        else:
            logger.info("GEMINI_API_KEY not set. Using heuristic fallback for AI features.")

    # ─── PUBLIC METHODS ───────────────────────────────────────────────────

    def analyze_ticket(self, subject: str, description: str, category: str) -> dict:
        """Analyze a ticket in a single API call (to avoid hitting rate limits)."""
        if self._available:
            try:
                prompt = (
                    "You are an AI assistant processing a customer support ticket. Analyze the following ticket details:\n\n"
                    f"Subject: {subject}\n"
                    f"Description: {description}\n"
                    f"Category: {category}\n\n"
                    "Respond with a valid JSON object containing exactly the following keys:\n"
                    "- \"summary\": A 1-2 sentence concise summary of the issue.\n"
                    "- \"is_spam\": A boolean (true or false) indicating if this is spam/junk.\n"
                    "- \"suggested_priority\": Suggest a priority (ONLY one of: LOW, MEDIUM, HIGH, CRITICAL).\n"
                    "- \"department\": Suggest the department to route to (e.g., Engineering, Billing, Customer Success, Security, Sales).\n\n"
                    "Return ONLY the JSON object without markdown formatting."
                )
                response = self._model.generate_content(
                    prompt,
                    generation_config={"response_mime_type": "application/json"}
                )
                data = json.loads(response.text.strip())
                # Validate keys and types
                summary = str(data.get("summary", ""))
                is_spam = bool(data.get("is_spam", False))
                priority = str(data.get("suggested_priority", "MEDIUM")).upper()
                if priority not in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
                    priority = "MEDIUM"
                department = str(data.get("department", "Customer Success"))
                return {
                    "summary": summary,
                    "is_spam": is_spam,
                    "suggested_priority": priority,
                    "department": department,
                }
            except Exception as e:
                logger.warning(f"Gemini ticket analysis failed: {e}. Using heuristic fallbacks.")
        
        # Fallback to heuristics
        return {
            "summary": self._heuristic_summary(subject, description),
            "is_spam": self._heuristic_spam_check(subject, description),
            "suggested_priority": self._heuristic_priority(subject, description),
            "department": self._heuristic_department(category),
        }

    def generate_summary(self, subject: str, description: str) -> str:
        """Generate an automatic ticket summary."""
        if self._available:
            return self._gemini_summary(subject, description)
        return self._heuristic_summary(subject, description)

    def detect_spam(self, subject: str, description: str) -> bool:
        """Detect if a ticket is likely spam."""
        if self._available:
            return self._gemini_spam_check(subject, description)
        return self._heuristic_spam_check(subject, description)

    def suggest_priority(self, subject: str, description: str) -> str:
        """Suggest a priority level for the ticket."""
        if self._available:
            return self._gemini_priority(subject, description)
        return self._heuristic_priority(subject, description)

    def suggest_department(
        self, subject: str, description: str, category: str
    ) -> str:
        """Suggest which department should handle the ticket."""
        if self._available:
            return self._gemini_department(subject, description, category)
        return self._heuristic_department(category)

    # ─── GEMINI IMPLEMENTATIONS ───────────────────────────────────────────

    def _gemini_summary(self, subject: str, description: str) -> str:
        try:
            prompt = (
                "Summarize this support ticket in 1-2 concise sentences.\n\n"
                f"Subject: {subject}\n"
                f"Description: {description}\n\n"
                "Summary:"
            )
            response = self._model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.warning(f"Gemini summary failed: {e}")
            return self._heuristic_summary(subject, description)

    def _gemini_spam_check(self, subject: str, description: str) -> bool:
        try:
            prompt = (
                "Analyze this support ticket and determine if it is spam or not. "
                "Respond with ONLY 'true' or 'false'.\n\n"
                f"Subject: {subject}\n"
                f"Description: {description}\n\n"
                "Is spam:"
            )
            response = self._model.generate_content(prompt)
            result = response.text.strip().lower()
            return result == "true"
        except Exception as e:
            logger.warning(f"Gemini spam check failed: {e}")
            return self._heuristic_spam_check(subject, description)

    def _gemini_priority(self, subject: str, description: str) -> str:
        try:
            prompt = (
                "Analyze this support ticket and suggest a priority level. "
                "Respond with ONLY one of: LOW, MEDIUM, HIGH, CRITICAL.\n\n"
                f"Subject: {subject}\n"
                f"Description: {description}\n\n"
                "Suggested priority:"
            )
            response = self._model.generate_content(prompt)
            result = response.text.strip().upper()
            if result in {"LOW", "MEDIUM", "HIGH", "CRITICAL"}:
                return result
            return "MEDIUM"
        except Exception as e:
            logger.warning(f"Gemini priority suggestion failed: {e}")
            return self._heuristic_priority(subject, description)

    def _gemini_department(
        self, subject: str, description: str, category: str
    ) -> str:
        try:
            prompt = (
                "Based on this support ticket, suggest the best department to handle it. "
                "Respond with ONLY the department name (e.g., 'Engineering', 'Billing', "
                "'Customer Success', 'Security', 'Sales').\n\n"
                f"Subject: {subject}\n"
                f"Description: {description}\n"
                f"Category: {category}\n\n"
                "Department:"
            )
            response = self._model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            logger.warning(f"Gemini department suggestion failed: {e}")
            return self._heuristic_department(category)

    # ─── HEURISTIC FALLBACKS ──────────────────────────────────────────────

    def _heuristic_summary(self, subject: str, description: str) -> str:
        """Simple truncation-based summary."""
        combined = f"{subject}. {description}"
        if len(combined) > 200:
            return combined[:197] + "..."
        return combined

    def _heuristic_spam_check(self, subject: str, description: str) -> bool:
        """Keyword-based spam detection."""
        spam_keywords = [
            "buy now", "click here", "free money", "winner", "lottery",
            "nigerian prince", "cryptocurrency", "act now", "limited time",
            "guaranteed", "no obligation", "100% free",
        ]
        text = f"{subject} {description}".lower()
        spam_count = sum(1 for kw in spam_keywords if kw in text)
        return spam_count >= 2

    def _heuristic_priority(self, subject: str, description: str) -> str:
        """Keyword-based priority suggestion."""
        text = f"{subject} {description}".lower()
        critical_kw = ["urgent", "emergency", "critical", "down", "outage", "crash", "data loss"]
        high_kw = ["important", "broken", "error", "fail", "cannot", "blocked", "security"]
        low_kw = ["question", "info", "how to", "feedback", "suggestion"]

        if any(kw in text for kw in critical_kw):
            return "CRITICAL"
        if any(kw in text for kw in high_kw):
            return "HIGH"
        if any(kw in text for kw in low_kw):
            return "LOW"
        return "MEDIUM"

    def _heuristic_department(self, category: str) -> str:
        """Map category to department."""
        mapping = {
            "BILLING": "Finance",
            "TECHNICAL": "Engineering",
            "GENERAL": "Customer Success",
            "ACCOUNT": "Account Management",
            "BUG_REPORT": "Engineering",
            "FEATURE_REQUEST": "Product",
        }
        return mapping.get(category, "General Support")
