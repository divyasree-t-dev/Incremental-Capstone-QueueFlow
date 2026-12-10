from concurrent.futures import ThreadPoolExecutor
from threading import Thread, Event, Lock
from queue import Empty
import time


class RoutingPipeline:

    def __init__(self, producer, service, max_workers=5):
        self.producer = producer
        self.service = service

        self.executor = ThreadPoolExecutor(
            max_workers=max_workers
        )

        self.stop_event = Event()
        self.dispatcher_thread = None

        # Latency measurement
        self.latencies = []
        self.latency_lock = Lock()

    def start(self):
        if self.dispatcher_thread and self.dispatcher_thread.is_alive():
            return

        self.stop_event.clear()

        self.dispatcher_thread = Thread(
            target=self._dispatch_requests,
            daemon=True
        )

        self.dispatcher_thread.start()
        print("Routing pipeline started.")

    def _dispatch_requests(self):
        request_queue = self.producer.request_queue

        while not self.stop_event.is_set() or not request_queue.empty():

            try:
                priority_item = request_queue.get(timeout=0.2)

                request_id = priority_item[2]

                # Capture request processing start time
                started_at = time.perf_counter()

                future = self.executor.submit(
                    self.service.route_request,
                    request_id
                )

                future.add_done_callback(
                    lambda completed, start=started_at:
                    self._handle_completion(completed, start)
                )

            except Empty:
                continue

    def _handle_completion(self, future, started_at):
        try:
            decision = future.result()

            print(
                f"Request {decision.request_id} assigned "
                f"to Agent {decision.agent_id}"
            )

        except Exception as error:
            print(f"Routing failed: {error}")

        finally:
            # Calculate routing latency
            elapsed = time.perf_counter() - started_at

            with self.latency_lock:
                self.latencies.append(elapsed)

            print(f"Routing latency: {elapsed:.4f} seconds")

            self.producer.request_queue.task_done()

    def get_average_latency(self):
        with self.latency_lock:
            if not self.latencies:
                return 0.0

            return sum(self.latencies) / len(self.latencies)

    def stop(self):
        self.stop_event.set()

        if self.dispatcher_thread:
            self.dispatcher_thread.join()

        self.producer.request_queue.join()

        self.executor.shutdown(wait=True)

        print("Routing pipeline stopped.")

        print(
            f"Average routing latency: "
            f"{self.get_average_latency():.4f} seconds"
        )
