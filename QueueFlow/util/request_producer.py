from queue import PriorityQueue, Full


class RequestProducer:

    def __init__(self, service, max_size=100):
        self.service = service
        self.request_queue = PriorityQueue(maxsize=max_size)

    def produce(self, request, timeout=2):
        self.service.submit_request(request)

        try:
            priority_item = (
                -request.priority,
                request.received_at.timestamp(),
                request.request_id
            )

            self.request_queue.put(priority_item, timeout=timeout)

            print(
                f"Request {request.request_id} added to priority queue."
            )

            return request.request_id

        except Full:
            raise RuntimeError(
                "Request queue is full. "
                "Request remains queued in the service."
            )