from abc import ABC, abstractmethod


class IQueueFlowService(ABC):

    @abstractmethod
    def register_agent(self, agent):
        pass

    @abstractmethod
    def update_agent_availability(self, agent_id, status):
        pass

    @abstractmethod
    def submit_request(self, request):
        pass

    @abstractmethod
    def route_request(self, request_id):
        pass

    @abstractmethod
    def assign_agent(self, request_id, agent_id):
        pass

    @abstractmethod
    def complete_request(self, request_id):
        pass

    @abstractmethod
    def escalate_request(self, request_id):
        pass

    @abstractmethod
    def pause_agent(self, agent_id):
        pass