class NoAgentsAvailableError(Exception):
    """Raised when no suitable agent is available."""

    def __init__(self, skill_id=None):
        self.skill_id = skill_id
        message = "No suitable agents are currently available."

        if skill_id is not None:
            message += f" Required Skill ID: {skill_id}"

        super().__init__(message)