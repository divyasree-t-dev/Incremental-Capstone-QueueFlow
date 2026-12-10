from concurrent.futures import ThreadPoolExecutor


class NotificationService:

    def __init__(self, max_workers=5):
        self.executor = ThreadPoolExecutor(
            max_workers=max_workers
        )

        self.subscribers = []

    def subscribe(self, callback):
        self.subscribers.append(callback)

    def _send_notification(self, callback, message):
        try:
            callback(message)
        except Exception as error:
            print(f"Notification error: {error}")

    def notify_all(self, message):
        futures = [
            self.executor.submit(
                self._send_notification,
                subscriber,
                message
            )
            for subscriber in self.subscribers
        ]

        for future in futures:
            future.result()

    def shutdown(self):
        self.executor.shutdown(wait=True)