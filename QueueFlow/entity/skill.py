class Skill:
    def __init__(self, skill_id=None, skill_name=""):
        self._skill_id = skill_id
        self.skill_name = skill_name

    @property
    def skill_id(self):
        return self._skill_id

    @property
    def skill_name(self):
        return self._skill_name

    @skill_name.setter
    def skill_name(self, value):
        if not isinstance(value, str) or not value.strip():
            raise ValueError("Skill name cannot be empty")
        self._skill_name = value.strip()

    def __str__(self):
        return f"Skill(ID={self._skill_id}, Name={self._skill_name})"
