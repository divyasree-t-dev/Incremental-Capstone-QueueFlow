import time
import unittest

from QueueFlow.dao.queue_flow_service import QueueFlowService
from QueueFlow.entity.agent import Agent
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.call_request import CallRequest
from QueueFlow.exception.no_agents_available_error import NoAgentsAvailableError


class TestQueueFlowPerformance(unittest.TestCase):

    def test_100_requests_with_40_agents(self):
        service = QueueFlowService()

        # Register 40 available agents
        for i in range(40):
            agent = service.register_agent(
                Agent(
                    first_name=f"Agent{i + 1}",
                    last_name="Test",
                    status="Available"
                )
            )

            service.add_agent_skill(
                AgentSkill(
                    agent_id=agent.agent_id,
                    skill_id=1,
                    proficiency_level=5
                )
            )

        # Submit 100 requests
        request_ids = []

        for i in range(100):
            request = CallRequest(
                customer_id=i + 1,
                required_skill_id=1,
                priority=3
            )

            service.submit_request(request)
            request_ids.append(request.request_id)

        # Measure routing performance
        start_time = time.perf_counter()

        successful = 0
        failed = 0
        latencies = []

        for request_id in request_ids:
            request_start = time.perf_counter()

            try:
                service.route_request(request_id)
                successful += 1
            except NoAgentsAvailableError:
                failed += 1

            latencies.append(
                time.perf_counter() - request_start
            )

        total_time = time.perf_counter() - start_time
        average_latency = sum(latencies) / len(latencies)

        print("\n========== PERFORMANCE RESULTS ==========")
        print("Total Agents       :", len(service.agents))
        print("Total Requests     :", len(request_ids))
        print("Successful Routes  :", successful)
        print("Failed Routes      :", failed)
        print(f"Total Time         : {total_time:.4f} seconds")
        print(f"Average Latency    : {average_latency:.6f} seconds")
        print("=========================================")

        self.assertEqual(successful, 40)
        self.assertEqual(failed, 60)
        self.assertLess(total_time, 5.0)


if __name__ == "__main__":
    unittest.main()
