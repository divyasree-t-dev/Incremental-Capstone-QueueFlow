import threading
import unittest
from queue import Queue

from QueueFlow.util.notification import NotificationService


class TestNotificationService(unittest.TestCase):

    def test_all_subscribers_receive_notification(self):
        service = NotificationService(max_workers=3)
        received = Queue()

        try:
            for name in ("Agent1", "Agent2", "Supervisor"):
                service.subscribe(
                    lambda message, subscriber=name:
                    received.put((subscriber, message))
                )

            service.notify_all("QueueFlow test alert")

            results = [received.get_nowait() for _ in range(3)]

            self.assertEqual(
                {name for name, message in results},
                {"Agent1", "Agent2", "Supervisor"}
            )

            self.assertTrue(
                all(message == "QueueFlow test alert"
                    for name, message in results)
            )

        finally:
            service.shutdown()

    def test_notifications_are_sent_concurrently(self):
        service = NotificationService(max_workers=3)
        barrier = threading.Barrier(3, timeout=3)
        received = Queue()

        def create_subscriber(name):
            def callback(message):
                barrier.wait()
                received.put((name, message))
            return callback

        try:
            for name in ("A", "B", "C"):
                service.subscribe(create_subscriber(name))

            service.notify_all("Concurrent alert")

            results = [received.get_nowait() for _ in range(3)]

            self.assertEqual(
                {name for name, message in results},
                {"A", "B", "C"}
            )

        finally:
            service.shutdown()

    def test_subscriber_error_does_not_block_others(self):
        service = NotificationService(max_workers=2)
        received = Queue()

        def failing_subscriber(message):
            raise RuntimeError("Test notification failure")

        def working_subscriber(message):
            received.put(message)

        try:
            service.subscribe(failing_subscriber)
            service.subscribe(working_subscriber)

            service.notify_all("Important alert")

            self.assertEqual(
                received.get_nowait(),
                "Important alert"
            )

        finally:
            service.shutdown()


if __name__ == "__main__":
    unittest.main()
