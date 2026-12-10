class AgentNotFoundError(Exception):
    """Raised when an agent cannot be found."""

    def __init__(self, agent_id):
        self.agent_id = agent_id
        super().__init__(f"Agent with ID {agent_id} was not found.")