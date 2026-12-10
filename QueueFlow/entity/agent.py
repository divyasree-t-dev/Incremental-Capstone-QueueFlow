
class Agent:
    VALID_STATUSES = {"Available", "Busy", "Offline", "Paused"}

    def __init__(self, agent_id=None, first_name="", last_name="", status="Offline"):
        self._agent_id = agent_id
        self._first_name = first_name
        self._last_name = last_name
        self.status = status

    @property
    def agent_id(self):
        return self._agent_id

    @property
    def first_name(self):
        return self._first_name

    @property
    def last_name(self):
        return self._last_name

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError("Invalid agent status")
        self._status = value

    @property
    def full_name(self):
        return f"{self._first_name} {self._last_name}".strip()

    def __str__(self):
        return f"Agent(ID={self._agent_id}, Name={self.full_name}, Status={self._status})"
