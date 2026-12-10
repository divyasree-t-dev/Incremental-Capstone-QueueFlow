from threading import Thread, Event


class SLAMonitor:

    def __init__(
        self,
        service,
        notification_service,
        interval=15,
        threshold_seconds=60
    ):
        self.service = service
        self.notification_service = notification_service
        self.interval = interval
        self.threshold_seconds = threshold_seconds

        self.stop_event = Event()
        self.thread = None
        self.alerted_request_ids = set()

    def check_sla(self):
        breaching_requests = self.service.get_sla_breaching_requests(
            self.threshold_seconds
        )

        current_breaching_ids = {
            request.request_id for request in breaching_requests
        }

        # Notify only newly breaching requests
        for request in breaching_requests:
            if request.request_id not in self.alerted_request_ids:
                self.notification_service.notify_all(
                    f"SLA WARNING: Request {request.request_id} "
                    f"is waiting beyond the allowed threshold."
                )

        # Remember current alerts; remove requests that are no longer breaching
        self.alerted_request_ids = current_breaching_ids

        print(
            f"SLA check completed. "
            f"Breaching requests: {len(breaching_requests)}"
        )

        return breaching_requests

    def _run(self):
        while not self.stop_event.wait(self.interval):
            try:
                self.check_sla()
            except Exception as error:
                print(f"SLA monitoring error: {error}")

    def start(self):
        if self.thread and self.thread.is_alive():
            return

        self.stop_event.clear()

        self.thread = Thread(
            target=self._run,
            daemon=True
        )

        self.thread.start()
        print(f"SLA monitoring started ({self.interval}-second interval).")

    def stop(self):
        self.stop_event.set()

        if self.thread:
            self.thread.join()

        print("SLA monitoring stopped.")
