import unittest
import asyncio

from datetime import datetime, timedelta, timezone

from QueueFlow.entity.agent import Agent
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.call_request import CallRequest

from QueueFlow.dao.queue_flow_service import QueueFlowService

from QueueFlow.exception.agent_not_found_error import AgentNotFoundError
from QueueFlow.exception.no_agents_available_error import NoAgentsAvailableError

from QueueFlow.util.analytics import QueueAnalytics


class TestQueueFlowSprint3(unittest.TestCase):

    def setUp(self):
        self.service = QueueFlowService()

        self.agent = self.service.register_agent(
            Agent(
                first_name="Arun",
                last_name="Kumar",
                status="Available"
            )
        )

        self.service.add_agent_skill(
            AgentSkill(
                agent_id=self.agent.agent_id,
                skill_id=1,
                proficiency_level=5
            )
        )

        self.request = CallRequest(
            customer_id=1,
            required_skill_id=1,
            priority=3
        )

        self.service.submit_request(self.request)

    def test_agent_registration(self):
        self.assertEqual(len(self.service.agents), 1)

    def test_agent_skill_mapping(self):
        self.assertEqual(len(self.service.agent_skills), 1)

    def test_request_submission(self):
        self.assertIn(
            self.request.request_id,
            self.service.requests
        )

    def test_successful_routing(self):
        decision = self.service.route_request(
            self.request.request_id
        )

        self.assertEqual(
            decision.agent_id,
            self.agent.agent_id
        )

        self.assertEqual(self.request.status, "Assigned")

    def test_agent_becomes_busy_after_routing(self):
        self.service.route_request(self.request.request_id)

        self.assertEqual(self.agent.status, "Busy")

    def test_complete_request(self):
        self.service.route_request(self.request.request_id)

        self.service.complete_request(self.request.request_id)

        self.assertEqual(self.request.status, "Completed")
        self.assertEqual(self.agent.status, "Available")

    def test_agent_not_found(self):
        with self.assertRaises(AgentNotFoundError):
            self.service.update_agent_availability(999, "Available")

    def test_no_agents_available(self):
        self.service.pause_agent(self.agent.agent_id)

        with self.assertRaises(NoAgentsAvailableError):
            self.service.route_request(self.request.request_id)

    def test_pause_agent(self):
        self.service.pause_agent(self.agent.agent_id)

        self.assertEqual(self.agent.status, "Paused")

    def test_escalate_request(self):
        self.service.escalate_request(self.request.request_id)

        self.assertEqual(self.request.status, "Escalated")
        self.assertEqual(self.request.priority, 4)

    def test_queue_depth_by_skill(self):
        result = self.service.get_queue_depth_by_skill()

        self.assertEqual(result[1], 1)

    def test_agents_by_status(self):
        result = self.service.get_agents_by_status()

        self.assertEqual(len(result["Available"]), 1)

    def test_sla_breaching_request(self):
        self.request.received_at = (
            datetime.now(timezone.utc) - timedelta(seconds=120)
        )

        result = self.service.get_sla_breaching_requests(60)

        self.assertEqual(len(result), 1)

    def test_worst_wait_skills(self):
        result = self.service.get_worst_wait_skills()

        self.assertEqual(result[0][0], 1)

    def test_async_skill_analytics(self):
        analytics = QueueAnalytics(self.service)

        result = asyncio.run(
            analytics.aggregate_by_skill()
        )

        self.assertEqual(result[0]["skill_id"], 1)
        self.assertEqual(result[0]["queue_depth"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)