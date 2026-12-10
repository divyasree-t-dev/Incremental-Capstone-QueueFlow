from datetime import datetime, timezone

class RoutingDecision:
    def __init__(
        self,
        decision_id=None,
        request_id=None,
        agent_id=None,
        routed_at=None,
        wait_seconds=0
    ):
        self.decision_id = decision_id
        self.request_id = request_id
        self.agent_id = agent_id
        self.routed_at = routed_at or datetime.now(timezone.utc)
        self.wait_seconds = wait_seconds

    @property
    def wait_seconds(self):
        return self._wait_seconds

    @wait_seconds.setter
    def wait_seconds(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Wait seconds cannot be negative")
        self._wait_seconds = value

    def __str__(self):
        return (
            f"RoutingDecision(ID={self.decision_id}, "
            f"RequestID={self.request_id}, "
            f"AgentID={self.agent_id}, "
            f"WaitSeconds={self._wait_seconds})"
        )
