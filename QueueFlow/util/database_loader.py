from QueueFlow.entity.agent import Agent
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.call_request import CallRequest
from QueueFlow.entity.chat_request import ChatRequest
from QueueFlow.entity.routing_decision import RoutingDecision


def load_database_data(service, dao):
    # Load agents
    agents = dao.get_all_agents()

    for row in agents:
        agent = Agent(
            agent_id=row["agent_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            status=row["status"]
        )
        service.agents[agent.agent_id] = agent

    # Load agent skills
    for row in dao.get_all_agent_skills():
        skill = AgentSkill(
            agent_skill_id=row["agent_skill_id"],
            agent_id=row["agent_id"],
            skill_id=row["skill_id"],
            proficiency_level=row["proficiency_level"]
        )
        service.agent_skills.append(skill)

    # Load requests
    requests = dao.get_all_requests()

    for row in requests:
        request_class = (
            CallRequest if row["channel"] == "Call"
            else ChatRequest
        )

        request = request_class(
            request_id=row["request_id"],
            customer_id=row["customer_id"],
            required_skill_id=row["required_skill_id"],
            priority=row["priority"],
            received_at=row["received_at"],
            status=row["status"]
        )

        service.requests[request.request_id] = request

    # Load routing decisions
    decisions = dao.get_all_routing_decisions()

    for row in decisions:
        decision = RoutingDecision(
            decision_id=row["decision_id"],
            request_id=row["request_id"],
            agent_id=row["agent_id"],
            routed_at=row["routed_at"],
            wait_seconds=row["wait_seconds"]
        )

        service.routing_decisions.append(decision)

        request = service.requests.get(row["request_id"])

        if request and request.status == "Assigned":
            service.assigned_agents[row["request_id"]] = row["agent_id"]

    # Update counters to avoid duplicate IDs
    service._agent_counter = max(service.agents.keys(), default=0) + 1
    service._request_counter = max(service.requests.keys(), default=0) + 1
    service._decision_counter = (
        max(
            (d.decision_id for d in service.routing_decisions),
            default=0
        ) + 1
    )

    print("\nDatabase data loaded successfully!")
    print(f"Agents: {len(service.agents)}")
    print(f"Agent Skills: {len(service.agent_skills)}")
    print(f"Requests: {len(service.requests)}")
    print(f"Routing Decisions: {len(service.routing_decisions)}")