class AgentSkill:
    def __init__(
        self,
        agent_skill_id=None,
        agent_id=None,
        skill_id=None,
        proficiency_level=1
    ):
        self.agent_skill_id = agent_skill_id
        self.agent_id = agent_id
        self.skill_id = skill_id
        self.proficiency_level = proficiency_level

    @property
    def proficiency_level(self):
        return self._proficiency_level

    @proficiency_level.setter
    def proficiency_level(self, value):
        if not isinstance(value, int) or not 1 <= value <= 5:
            raise ValueError("Proficiency level must be between 1 and 5")
        self._proficiency_level = value

    def __str__(self):
        return (
            f"AgentSkill(AgentID={self.agent_id}, "
            f"SkillID={self.skill_id}, "
            f"Proficiency={self._proficiency_level})"
        )
