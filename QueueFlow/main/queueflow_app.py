import time
import asyncio

from QueueFlow.entity.agent import Agent
from QueueFlow.entity.agent_skill import AgentSkill
from QueueFlow.entity.call_request import CallRequest
from QueueFlow.entity.chat_request import ChatRequest

from QueueFlow.dao.queue_flow_service import QueueFlowService

from QueueFlow.util.request_producer import RequestProducer
from QueueFlow.util.routing_pipeline import RoutingPipeline
from QueueFlow.util.sla_monitor import SLAMonitor
from QueueFlow.util.analytics import QueueAnalytics
from QueueFlow.util.notification import NotificationService


def display_dashboard(service):

    print("\n" + "=" * 55)
    print("             QUEUEFLOW LIVE DASHBOARD")
    print("=" * 55)

    agents_by_status = service.get_agents_by_status()

    print("\nAGENT STATUS")

    for status in ["Available", "Busy", "Paused", "Offline"]:
        agents = agents_by_status.get(status, [])
        print(f"{status:<12}: {len(agents)}")

    print("\nQUEUE DEPTH BY SKILL")

    queue_depths = service.get_queue_depth_by_skill()

    if not queue_depths:
        print("No pending requests.")
    else:
        for skill_id, depth in queue_depths.items():
            print(f"Skill {skill_id}: {depth} requests")

    print("\nROUTING DECISIONS")

    for decision in service.routing_decisions:
        print(
            f"Request {decision.request_id} -> "
            f"Agent {decision.agent_id} | "
            f"Wait: {decision.wait_seconds}s"
        )

    print("\nWORST WAITING SKILLS")

    for skill_id, average_wait in service.get_worst_wait_skills():
        print(
            f"Skill {skill_id}: "
            f"Average wait {average_wait:.2f}s"
        )

    print("=" * 55)


def main():

    service = QueueFlowService()

    # Create agents
    agent1 = service.register_agent(
        Agent(first_name="Arun", last_name="Kumar", status="Available")
    )

    agent2 = service.register_agent(
        Agent(first_name="Priya", last_name="Ravi", status="Available")
    )

    agent3 = service.register_agent(
        Agent(first_name="Kavin", last_name="Raj", status="Available")
    )

    # Skill ID 1 = General Support
    # Skill ID 2 = Technical Support

    service.add_agent_skill(
        AgentSkill(agent_id=agent1.agent_id, skill_id=1, proficiency_level=5)
    )

    service.add_agent_skill(
        AgentSkill(agent_id=agent2.agent_id, skill_id=1, proficiency_level=4)
    )

    service.add_agent_skill(
        AgentSkill(agent_id=agent3.agent_id, skill_id=2, proficiency_level=5)
    )

    # Notification setup
    notification_service = NotificationService()

    notification_service.subscribe(
        lambda message: print(f"\n[SUPERVISOR NOTIFICATION] {message}")
    )

    notification_service.subscribe(
        lambda message: print(f"[SYSTEM ALERT] {message}")
    )

    # Request producer and routing pipeline
    producer = RequestProducer(service, max_size=100)

    pipeline = RoutingPipeline(
        producer,
        service,
        max_workers=5
    )

    # SLA monitoring
    sla_monitor = SLAMonitor(
        service,
        notification_service,
        interval=15,
        threshold_seconds=60
    )

    analytics = QueueAnalytics(service)

    pipeline.start()
    sla_monitor.start()

    try:
        # Initial requests
        producer.produce(
            CallRequest(
                customer_id=1,
                required_skill_id=1,
                priority=3
            )
        )

        producer.produce(
            ChatRequest(
                customer_id=2,
                required_skill_id=2,
                priority=5
            )
        )

        time.sleep(1)

        while True:

            print("\n========== QUEUEFLOW MENU ==========")
            print("1. View Live Dashboard")
            print("2. Submit Call Request")
            print("3. Submit Chat Request")
            print("4. Escalate Request")
            print("5. Complete Request")
            print("6. View Async Analytics")
            print("7. Run SLA Check")
            print("8. Exit")

            choice = input("Enter your choice: ").strip()

            if choice == "1":
                display_dashboard(service)

            elif choice == "2":
                customer_id = int(input("Customer ID: "))
                skill_id = int(input("Required Skill ID: "))
                priority = int(input("Priority (0-5): "))

                request = CallRequest(
                    customer_id=customer_id,
                    required_skill_id=skill_id,
                    priority=priority
                )

                producer.produce(request)

            elif choice == "3":
                customer_id = int(input("Customer ID: "))
                skill_id = int(input("Required Skill ID: "))
                priority = int(input("Priority (0-5): "))

                request = ChatRequest(
                    customer_id=customer_id,
                    required_skill_id=skill_id,
                    priority=priority
                )

                producer.produce(request)

            elif choice == "4":
                request_id = int(input("Request ID to escalate: "))

                request = service.escalate_request(request_id)

                notification_service.notify_all(
                    f"Request {request_id} escalated. "
                    f"New priority: {request.priority}"
                )

            elif choice == "5":
                request_id = int(input("Request ID to complete: "))

                service.complete_request(request_id)

                print(f"Request {request_id} completed.")

            elif choice == "6":
                asyncio.run(analytics.display_analytics())

            elif choice == "7":
                sla_monitor.check_sla()

            elif choice == "8":
                print("Shutting down QueueFlow...")
                break

            else:
                print("Invalid choice. Please try again.")

    except (ValueError, KeyError, RuntimeError) as error:
        print(f"Operation failed: {error}")

    except Exception as error:
        print(f"Unexpected error: {error}")

    finally:
        sla_monitor.stop()
        pipeline.stop()
        notification_service.shutdown()


if __name__ == "__main__":
    main()