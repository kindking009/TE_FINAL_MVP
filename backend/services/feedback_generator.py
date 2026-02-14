from backend.ai.gemini_client import GeminiClient

class FeedbackGenerator:
    """
    Service responsible for generating communication content for candidates.
    Abstracts the AI interaction for feedback generation.
    """

    def __init__(self):
        self.ai_client = GeminiClient()

    async def generate_rejection_email(
            self,
            candidate_name: str,
            vacancy_title: str,
            reasoning: str
    ) -> str:
        """
        Generates a polite, personalized rejection email based on the AI's analysis.

        :param candidate_name: Full name of the candidate
        :param vacancy_title: Title of the job they applied for
        :param reasoning: The technical reasoning extracted from the screening result
        :return: A formatted email body string
        """

        # We delegate the actual text generation to the AI client,
        # but this service layer could handle templates, logging, or
        # email sending logic in a future iteration.

        email_content = await self.ai_client.generate_feedback(
            candidate_name=candidate_name,
            vacancy_title=vacancy_title,
            reasoning=reasoning
        )

        return email_content