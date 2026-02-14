from typing import List
from backend.models.application import Application

class RankingService:
    @staticmethod
    def rank_applications(applications: List[Application]) -> List[Application]:
        """
        Ранжирует кандидатов по match_score.
        """
        def get_score(app: Application):
            # Если результат скрининга есть, берем балл, иначе -1
            if app.screening_result:
                return app.screening_result.match_score
            return -1

        return sorted(applications, key=get_score, reverse=True)