from QueueFlow.entity.request import Request

class CallRequest(Request):
    def get_channel(self):
        return "Call"
