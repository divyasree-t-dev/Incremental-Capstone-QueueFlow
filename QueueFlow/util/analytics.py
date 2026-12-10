import asyncio


class QueueAnalytics:

    def __init__(self, service):
        self.service = service

    async def _aggregate_skill(self, skill_id, queue_depth):
        # Simulate an asynchronous analytics operation
        await asyncio.sleep(0)

        return {
            "skill_id": skill_id,
            "queue_depth": queue_depth
        }

    async def aggregate_by_skill(self):
        queue_depths = self.service.get_queue_depth_by_skill()

        tasks = [
            self._aggregate_skill(skill_id, depth)
            for skill_id, depth in queue_depths.items()
        ]

        results = await asyncio.gather(*tasks)

        return results

    async def display_analytics(self):
        results = await self.aggregate_by_skill()

        print("\n========== SKILL-WISE QUEUE ANALYTICS ==========")

        if not results:
            print("No pending requests.")

        for item in results:
            print(
                f"Skill ID: {item['skill_id']} | "
                f"Queue Depth: {item['queue_depth']}"
            )

        return results