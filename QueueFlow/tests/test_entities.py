import unittest

from QueueFlow.entity.agent import Agent
from QueueFlow.entity.skill import Skill
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.customer import Customer
from QueueFlow.entity.request import Request
from QueueFlow.entity.call_request import CallRequest
from QueueFlow.entity.chat_request import ChatRequest
from QueueFlow.entity.routing_decision import RoutingDecision


class TestQueueFlowEntities(unittest.TestCase):

    def test_agent_creation(self):
        agent = Agent(1, "Divya", "Sree", "Available")
        self.assertEqual(agent.full_name, "Divya Sree")
        self.assertEqual(agent.status, "Available")

    def test_agent_status_validation(self):
        agent = Agent(1, "Divya", "Sree")
        with self.assertRaises(ValueError):
            agent.status = "Unknown"

    def test_skill_creation(self):
        skill = Skill(1, "Python")
        self.assertEqual(skill.skill_name, "Python")

    def test_skill_name_validation(self):
        skill = Skill(1, "Python")
        with self.assertRaises(ValueError):
            skill.skill_name = ""

    def test_agent_skill_creation(self):
        mapping = AgentSkill(1, 1, 1, 4)
        self.assertEqual(mapping.proficiency_level, 4)

    def test_agent_skill_proficiency_validation(self):
        with self.assertRaises(ValueError):
            AgentSkill(1, 1, 1, 6)

    def test_customer_creation(self):
        customer = Customer(1, "Arun", "Kumar", "Premium")
        self.assertEqual(customer.full_name, "Arun Kumar")
        self.assertEqual(customer.tier, "Premium")

    def test_customer_tier_validation(self):
        with self.assertRaises(ValueError):
            Customer(1, "Arun", "Kumar", "Gold")

    def test_call_request_creation(self):
        request = CallRequest(1, 1, 2, 3)
        self.assertEqual(request.get_channel(), "Call")
        self.assertEqual(request.status, "Queued")

    def test_chat_request_creation(self):
        request = ChatRequest(2, 1, 1, 2)
        self.assertEqual(request.get_channel(), "Chat")

    def test_request_is_abstract(self):
        with self.assertRaises(TypeError):
            Request()

    def test_request_priority_validation(self):
        with self.assertRaises(ValueError):
            CallRequest(1, 1, 1, 6)

    def test_request_status_validation(self):
        request = ChatRequest(2, 1, 1, 2)
        with self.assertRaises(ValueError):
            request.status = "Invalid"

    def test_routing_decision_creation(self):
        decision = RoutingDecision(1, 1, 2, wait_seconds=30)
        self.assertEqual(decision.wait_seconds, 30)

    def test_routing_decision_wait_validation(self):
        with self.assertRaises(ValueError):
            RoutingDecision(1, 1, 2, wait_seconds=-5)


if __name__ == "__main__":
    unittest.main(verbosity=2)
