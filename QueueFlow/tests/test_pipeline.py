import time
import unittest
from contextlib import redirect_stdout
from io import StringIO

from QueueFlow.dao.queue_flow_service import QueueFlowService
from QueueFlow.entity.agent import Agent
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.call_request import CallRequest
from QueueFlow.util.request_producer import RequestProducer
from QueueFlow.util.routing_pipeline import RoutingPipeline


class TestRoutingPipeline(unittest.TestCase):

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

        producer = RequestProducer(service, max_size=100)

        pipeline = RoutingPipeline(
            producer,
            service,
            max_workers=10
        )

        start_time = time.perf_counter()

        try:
            with redirect_stdout(StringIO()):
                pipeline.start()

                # Submit 100 requests
                for i in range(100):
                    request = CallRequest(
                        customer_id=i + 1,
                        required_skill_id=1,
                        priority=3
                    )
                    producer.produce(request)

                # Wait until all requests are processed
                pipeline.stop()

            total_time = time.perf_counter() - start_time

            processed = len(pipeline.latencies)
            busy_agents = sum(
                1 for agent in service.agents.values()
                if agent.status == "Busy"
            )

            print("\n========== PIPELINE PERFORMANCE ==========")
            print("Total Agents       :", 40)
            print("Total Requests     :", 100)
            print("Processed Requests:", processed)
            print("Busy Agents        :", busy_agents)
            print(f"Total Time         : {total_time:.4f} seconds")
            print(
                f"Average Latency    : "
                f"{pipeline.get_average_latency():.6f} seconds"
            )
            print("==========================================")

            self.assertEqual(processed, 100)
            self.assertEqual(busy_agents, 40)
            self.assertLess(total_time, 5.0)

        finally:
            if pipeline.executor:
                # Pipeline.stop() shuts down the executor.
                pass


if __name__ == "__main__":
    unittest.main()
