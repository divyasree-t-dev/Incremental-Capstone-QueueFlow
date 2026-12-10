
import threading
import unittest

from QueueFlow.dao.queue_flow_service import QueueFlowService
from QueueFlow.entity.agent import Agent
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.call_request import CallRequest
from QueueFlow.exception.no_agents_available_error import NoAgentsAvailableError


class TestQueueFlowConcurrency(unittest.TestCase):

    def setUp(self):
        self.service = QueueFlowService()

        # Agent must be Available for routing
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

        self.request_ids = []

        for i in range(10):
            request = CallRequest(
                customer_id=i + 1,
                required_skill_id=1,
                priority=3
            )
            self.service.submit_request(request)
            self.request_ids.append(request.request_id)

    def test_same_agent_not_assigned_to_multiple_requests(self):
        barrier = threading.Barrier(10)
        successful_assignments = []
        failed_assignments = []
        result_lock = threading.Lock()

        def route_request(request_id):
            barrier.wait()

            try:
                decision = self.service.route_request(request_id)

                with result_lock:
                    successful_assignments.append(decision)

            except NoAgentsAvailableError:
                with result_lock:
                    failed_assignments.append(request_id)

        threads = []

        for request_id in self.request_ids:
            thread = threading.Thread(
                target=route_request,
                args=(request_id,)
            )
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        self.assertEqual(len(successful_assignments), 1)
        self.assertEqual(len(failed_assignments), 9)

        assigned_agent_ids = [
            decision.agent_id
            for decision in successful_assignments
        ]

        self.assertEqual(
            len(assigned_agent_ids),
            len(set(assigned_agent_ids))
        )

    def test_agent_status_after_concurrent_routing(self):
        results = []
        result_lock = threading.Lock()

        def route_request(request_id):
            try:
                self.service.route_request(request_id)
                result = "success"
            except NoAgentsAvailableError:
                result = "unavailable"

            with result_lock:
                results.append(result)

        threads = []

        for request_id in self.request_ids:
            thread = threading.Thread(
                target=route_request,
                args=(request_id,)
            )
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        self.assertEqual(results.count("success"), 1)
        self.assertEqual(self.agent.status, "Busy")


if __name__ == "__main__":
    unittest.main()
