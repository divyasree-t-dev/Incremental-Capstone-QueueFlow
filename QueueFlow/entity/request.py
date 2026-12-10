from abc import ABC, abstractmethod
from datetime import datetime, timezone


class Request(ABC):
    VALID_STATUSES = {"Queued", "Assigned", "Completed", "Escalated"}

    def __init__(
        self,
        request_id=None,
        customer_id=None,
        required_skill_id=None,
        priority=0,
        received_at=None,
        status="Queued"
    ):
        if not isinstance(priority, int) or not 0 <= priority <= 5:
            raise ValueError("Priority must be between 0 and 5")

        self.request_id = request_id
        self.customer_id = customer_id
        self.required_skill_id = required_skill_id
        self.priority = priority
        self.received_at = received_at or datetime.now(timezone.utc)
        self.status = status

    @property
    def status(self):
        return self._status

    @status.setter
    def status(self, value):
        if value not in self.VALID_STATUSES:
            raise ValueError("Invalid request status")
        self._status = value

    @abstractmethod
    def get_channel(self):
        pass

    def __str__(self):
        return (
            f"{self.__class__.__name__}(ID={self.request_id}, "
            f"CustomerID={self.customer_id}, "
            f"SkillID={self.required_skill_id}, "
            f"Priority={self.priority}, "
            f"Channel={self.get_channel()}, "
            f"Status={self.status})"
        )
