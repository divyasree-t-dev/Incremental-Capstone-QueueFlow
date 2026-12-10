from QueueFlow.dao.queue_flow_service import QueueFlowService
from QueueFlow.exception.agent_not_found_error import AgentNotFoundError
from QueueFlow.exception.no_agents_available_error import NoAgentsAvailableError
from QueueFlow.entity.routing_decision import RoutingDecision

class SQLQueueFlowService(QueueFlowService):

    def __init__(self, dao):
        super().__init__()
        self.dao = dao

    def register_agent(self, agent):
        if agent.agent_id is None:
            agent._agent_id = self.dao.create_agent(
                agent.first_name,
                agent.last_name,
                agent.status
            )

        registered_agent = super().register_agent(agent)

        self._agent_counter = max(
            self._agent_counter,
            agent.agent_id + 1
        )

        return registered_agent

    def add_agent_skill(self, agent_skill):
        self.dao.assign_skill_to_agent(
            agent_skill.agent_id,
            agent_skill.skill_id,
            agent_skill.proficiency_level
        )

        return super().add_agent_skill(agent_skill)

    def update_agent_availability(self, agent_id, status):
        # Validate agent before updating database
        if agent_id not in self.agents:
            raise AgentNotFoundError(agent_id)

        self.dao.update_agent_status(agent_id, status)

        return super().update_agent_availability(agent_id, status)

    def submit_request(self, request):
        if request.request_id is not None:
            raise ValueError("New request must not already have an ID.")

        if request.customer_id is None:
            raise ValueError("Customer ID is required.")

        request_id = self.dao.create_request(
            customer_id=request.customer_id,
            skill_id=request.required_skill_id,
            priority=request.priority,
            channel=request.get_channel(),
            status=request.status
        )

        request.request_id = request_id

        try:
            result = super().submit_request(request)
        except Exception:
            # Avoid leaving an unregistered in-memory request
            request.request_id = None
            raise

        self._request_counter = max(
            self._request_counter,
            request_id + 1
        )

        return result

        
    def assign_agent(self, request_id, agent_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            agent = self.agents.get(agent_id)

            if agent is None:
                raise AgentNotFoundError(agent_id)

            if agent.status != "Available":
                raise NoAgentsAvailableError(request.required_skill_id)

            has_skill = any(
                mapping.agent_id == agent_id
                and mapping.skill_id == request.required_skill_id
                for mapping in self.agent_skills
            )

            if not has_skill:
                raise NoAgentsAvailableError(request.required_skill_id)

            if request.status not in {"Queued", "Escalated"}:
                raise ValueError("Request is not eligible for assignment.")

            wait_seconds = self._get_wait_seconds(request)

            # Save assignment in SQL Server first
            decision_id = self.dao.save_assignment(
                request_id,
                agent_id,
                wait_seconds
            )

            # Update in-memory state
            agent.status = "Busy"
            request.status = "Assigned"
            self.assigned_agents[request_id] = agent_id

            decision = RoutingDecision(
                decision_id=decision_id,
                request_id=request_id,
                agent_id=agent_id,
                wait_seconds=wait_seconds
            )

            self._decision_counter = max(
                self._decision_counter,
                decision_id + 1
            )

            self.routing_decisions.append(decision)

            return decision

        
    def complete_request(self, request_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            if request.status != "Assigned":
                raise ValueError("Request is not currently assigned.")

            agent_id = self.assigned_agents.get(request_id)

            if agent_id is None:
                raise ValueError("No assigned agent found for this request.")

            # Update SQL Server first
            self.dao.complete_assignment(request_id, agent_id)

            # Update in-memory state after DB success
            request.status = "Completed"
            self.assigned_agents.pop(request_id, None)
            self.agents[agent_id].status = "Available"

            return request

        
    def escalate_request(self, request_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            if request.status not in {"Queued", "Escalated"}:
                raise ValueError("Request is not eligible for escalation.")

            new_priority = min(5, request.priority + 1)

            # Update SQL Server first
            self.dao.save_escalation(request_id, new_priority)

            # Update in-memory state
            request.priority = new_priority
            request.status = "Escalated"

            return request
