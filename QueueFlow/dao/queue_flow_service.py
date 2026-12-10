from threading import RLock
from datetime import datetime, timezone

from QueueFlow.dao.i_queue_flow_service import IQueueFlowService
from QueueFlow.entity.routing_decision import RoutingDecision
from QueueFlow.exception.agent_not_found_error import AgentNotFoundError
from QueueFlow.exception.no_agents_available_error import NoAgentsAvailableError


class QueueFlowService(IQueueFlowService):

    def __init__(self):
        self.agents = {}
        self.agent_skills = []
        self.requests = {}
        self.routing_decisions = []
        self.assigned_agents = {}

        self._agent_counter = 1
        self._request_counter = 1
        self._decision_counter = 1

        self.lock = RLock()

    def register_agent(self, agent):
        with self.lock:
            if agent.agent_id is None:
                agent._agent_id = self._agent_counter
                self._agent_counter += 1

            if agent.agent_id in self.agents:
                raise ValueError("Agent ID already exists.")

            self.agents[agent.agent_id] = agent
            return agent

    def add_agent_skill(self, agent_skill):
        with self.lock:
            if agent_skill.agent_id not in self.agents:
                raise AgentNotFoundError(agent_skill.agent_id)

            self.agent_skills.append(agent_skill)

    def update_agent_availability(self, agent_id, status):
        with self.lock:
            agent = self.agents.get(agent_id)

            if agent is None:
                raise AgentNotFoundError(agent_id)

            agent.status = status
            return agent

    def submit_request(self, request):
        with self.lock:
            if request.request_id is None:
                request.request_id = self._request_counter
                self._request_counter += 1

            if request.request_id in self.requests:
                raise ValueError("Request ID already exists.")

            self.requests[request.request_id] = request
            return request

    def _get_wait_seconds(self, request):
        received_at = request.received_at

        if received_at.tzinfo is None:
            received_at = received_at.replace(tzinfo=timezone.utc)

        current_time = datetime.now(timezone.utc)
        return max(0, int((current_time - received_at).total_seconds()))

    def _get_suitable_agents(self, skill_id):
        suitable_agents = []

        for mapping in self.agent_skills:
            if mapping.skill_id == skill_id:
                agent = self.agents.get(mapping.agent_id)

                if agent and agent.status == "Available":
                    suitable_agents.append(
                        (mapping.proficiency_level, agent)
                    )

        # Highest proficiency first
        suitable_agents.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return [agent for _, agent in suitable_agents]

    def route_request(self, request_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            if request.status not in {"Queued", "Escalated"}:
                raise ValueError("Request is not eligible for routing.")

            suitable_agents = self._get_suitable_agents(
                request.required_skill_id
            )

            if not suitable_agents:
                raise NoAgentsAvailableError(
                    request.required_skill_id
                )

            selected_agent = suitable_agents[0]

            return self.assign_agent(
                request_id,
                selected_agent.agent_id
            )

    def assign_agent(self, request_id, agent_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            agent = self.agents.get(agent_id)

            if agent is None:
                raise AgentNotFoundError(agent_id)

            if agent.status != "Available":
                raise NoAgentsAvailableError(
                    request.required_skill_id
                )

            has_skill = any(
                mapping.agent_id == agent_id
                and mapping.skill_id == request.required_skill_id
                for mapping in self.agent_skills
            )

            if not has_skill:
                raise NoAgentsAvailableError(
                    request.required_skill_id
                )

            if request.status not in {"Queued", "Escalated"}:
                raise ValueError("Request is not eligible for assignment.")

            wait_seconds = self._get_wait_seconds(request)

            agent.status = "Busy"
            request.status = "Assigned"
            self.assigned_agents[request_id] = agent_id

            decision = RoutingDecision(
                decision_id=self._decision_counter,
                request_id=request_id,
                agent_id=agent_id,
                wait_seconds=wait_seconds
            )

            self._decision_counter += 1
            self.routing_decisions.append(decision)

            return decision

    def complete_request(self, request_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            if request.status != "Assigned":
                raise ValueError("Only assigned requests can be completed.")

            request.status = "Completed"

            agent_id = self.assigned_agents.pop(request_id, None)

            if agent_id is not None:
                self.agents[agent_id].status = "Available"

            return request

    def escalate_request(self, request_id):
        with self.lock:
            request = self.requests.get(request_id)

            if request is None:
                raise ValueError(f"Request {request_id} not found.")

            if request.status not in {"Queued", "Escalated"}:
                raise ValueError("Only queued requests can be escalated.")

            request.priority = min(5, request.priority + 1)
            request.status = "Escalated"

            return request

    def pause_agent(self, agent_id):
        return self.update_agent_availability(agent_id, "Paused")

    # ---------------- ANALYTICS ----------------

    def get_agents_by_status(self):
        with self.lock:
            result = {}

            for agent in self.agents.values():
                result.setdefault(agent.status, []).append(agent)

            return result

    def get_queue_depth_by_skill(self):
        with self.lock:
            result = {}

            for request in self.requests.values():
                if request.status in {"Queued", "Escalated"}:
                    skill_id = request.required_skill_id
                    result[skill_id] = result.get(skill_id, 0) + 1

            return result

    def get_sla_breaching_requests(self, threshold_seconds=60):
        with self.lock:
            result = []

            for request in self.requests.values():
                if request.status in {"Queued", "Escalated"}:
                    if self._get_wait_seconds(request) >= threshold_seconds:
                        result.append(request)

            return result

    def get_worst_wait_skills(self):
        with self.lock:
            wait_data = {}

            for request in self.requests.values():
                if request.status in {"Queued", "Escalated"}:
                    skill_id = request.required_skill_id
                    wait = self._get_wait_seconds(request)

                    wait_data.setdefault(skill_id, []).append(wait)

            averages = {
                skill_id: sum(waits) / len(waits)
                for skill_id, waits in wait_data.items()
            }

            return sorted(
                averages.items(),
                key=lambda item: item[1],
                reverse=True
            )