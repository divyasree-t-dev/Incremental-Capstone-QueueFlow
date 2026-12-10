import unittest

from QueueFlow.dao.sql_queue_flow_dao import SQLQueueFlowDAO
from QueueFlow.dao.sql_queue_flow_service import SQLQueueFlowService
from QueueFlow.entity.chat_request import ChatRequest
from QueueFlow.util.database_loader import load_database_data
from QueueFlow.util.db_connection import get_connection


class TestSQLQueueFlowService(unittest.TestCase):

    def setUp(self):
        self.dao = SQLQueueFlowDAO()
        self.service = SQLQueueFlowService(self.dao)

        load_database_data(self.service, self.dao)

    def test_sql_routing_and_completion(self):
        request = ChatRequest(
            customer_id=15,
            required_skill_id=1,
            priority=5
        )

        self.service.submit_request(request)
        request_id = request.request_id

        decision = self.service.route_request(request_id)

        self.assertIsNotNone(decision)
        self.assertEqual(request.status, "Assigned")

        connection = get_connection()
        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT Status FROM Request WHERE RequestID = ?",
                request_id
            )
            self.assertEqual(cursor.fetchone()[0], "Assigned")

            cursor.execute(
                "SELECT Status FROM Agent WHERE AgentID = ?",
                decision.agent_id
            )
            self.assertEqual(cursor.fetchone()[0], "Busy")

        finally:
            connection.close()

        self.service.complete_request(request_id)

        connection = get_connection()
        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT Status FROM Request WHERE RequestID = ?",
                request_id
            )
            self.assertEqual(cursor.fetchone()[0], "Completed")

            cursor.execute(
                "SELECT Status FROM Agent WHERE AgentID = ?",
                decision.agent_id
            )
            self.assertEqual(cursor.fetchone()[0], "Available")

        finally:
            connection.close()


    def test_sql_escalation(self):
        request = ChatRequest(
            customer_id=15,
            required_skill_id=1,
            priority=2
        )

        self.service.submit_request(request)
        request_id = request.request_id

        result = self.service.escalate_request(request_id)

        self.assertEqual(result.priority, 3)
        self.assertEqual(result.status, "Escalated")

        connection = get_connection()
        try:
            cursor = connection.cursor()

            cursor.execute(
                "SELECT Priority, Status FROM Request WHERE RequestID = ?",
                request_id
            )

            row = cursor.fetchone()

            self.assertEqual(row[0], 3)
            self.assertEqual(row[1], "Escalated")

        finally:
            connection.close()


if __name__ == "__main__":
    unittest.main()
