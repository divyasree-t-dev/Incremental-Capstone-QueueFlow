from QueueFlow.entity.request import Request

class ChatRequest(Request):
    def get_channel(self):
        return "Chat"
