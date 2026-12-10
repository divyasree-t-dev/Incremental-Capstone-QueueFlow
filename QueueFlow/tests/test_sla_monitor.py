import unittest
from unittest.mock import Mock

from QueueFlow.util.sla_monitor import SLAMonitor


class TestSLAMonitor(unittest.TestCase):

    def setUp(self):
        self.service = Mock()
        self.notification_service = Mock()

        self.monitor = SLAMonitor(
            service=self.service,
            notification_service=self.notification_service,
            interval=15,
            threshold_seconds=60
        )

    def test_no_sla_breaches(self):
        self.service.get_sla_breaching_requests.return_value = []

        result = self.monitor.check_sla()

        self.assertEqual(result, [])
        self.notification_service.notify_all.assert_not_called()

    def test_sla_breach_sends_notification(self):
        request = Mock()
        request.request_id = 101

        self.service.get_sla_breaching_requests.return_value = [request]

        result = self.monitor.check_sla()

        self.assertEqual(len(result), 1)

        self.notification_service.notify_all.assert_called_once_with(
            "SLA WARNING: Request 101 "
            "is waiting beyond the allowed threshold."
        )

    def test_sla_check_uses_configured_threshold(self):
        self.service.get_sla_breaching_requests.return_value = []

        self.monitor.check_sla()

        self.service.get_sla_breaching_requests.assert_called_once_with(60)


if __name__ == "__main__":
    unittest.main()
