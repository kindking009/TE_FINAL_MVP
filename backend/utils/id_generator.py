import uuid
import secrets
import string

class IDGenerator:
    """
    Utility service for generating unique identifiers.
    Useful for generating reference numbers, tracking IDs, or
    obfuscated public IDs for candidates.
    """

    @staticmethod
    def generate_uuid() -> str:
        """
        Generates a standard UUID4 string.
        """
        return str(uuid.uuid4())

    @staticmethod
    def generate_reference_code(prefix: str = "APP", length: int = 8) -> str:
        """
        Generates a human-readable alphanumeric reference code.
        Example: APP-K3J9-X2P1

        :param prefix: The string prefix for the ID (e.g., 'VAC', 'APP')
        :param length: Number of random characters
        :return: A formatted reference string
        """
        alphabet = string.ascii_uppercase + string.digits
        # Using secrets for cryptographically strong randomness
        code = ''.join(secrets.choice(alphabet) for _ in range(length))

        # Split into blocks of 4 for better readability
        formatted_code = '-'.join(code[i:i+4] for i in range(0, len(code), 4))

        return f"{prefix}-{formatted_code}"

    @staticmethod
    def generate_anonymized_id() -> str:
        """
        Generates a short, non-identifiable ID for use during
        the AI screening process to further decouple PII.
        """
        return f"CAND-{secrets.token_hex(4).upper()}"