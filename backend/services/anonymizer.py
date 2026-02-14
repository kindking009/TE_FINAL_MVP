import re

class Anonymizer:
    """
    Service responsible for stripping Personally Identifiable Information (PII)
    from candidate resumes before AI analysis.
    """

    # Regex for Email
    EMAIL_REGEX = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'

    # Regex for Phone Numbers (supporting various formats)
    PHONE_REGEX = r'(\+?\d{1,3}[-.\s]?)?(\(?\d{3}\)?[-.\s]?)?\d{3}[-.\s]?\d{4}'

    @classmethod
    def anonymize(cls, text: str) -> str:
        """
        Replaces emails and phone numbers with placeholders.

        :param text: Raw resume text
        :return: Anonymized text
        """
        if not text:
            return ""

        # mask emails
        text = re.sub(cls.EMAIL_REGEX, "[EMAIL_REDACTED]", text)

        # mask phones
        text = re.sub(cls.PHONE_REGEX, "[PHONE_REDACTED]", text)

        return text