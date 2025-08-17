import asyncio
from typing import Awaitable, Callable, Dict, Any, List

Event = Dict[str, Any]


class Simulator:
	"""Simulates Douyin live room events for local testing."""

	def __init__(self) -> None:
		self.sample_events: List[Event] = [
			{"type": "entry", "user": "小明", "content": "进入直播间"},
			{"type": "barrage", "user": "小红", "content": "主持人今天玩什么游戏？"},
			{"type": "gift", "user": "小李", "gift_name": "玫瑰", "gift_count": 10, "content": "送出玫瑰 x10"},
			{"type": "barrage", "user": "路人甲", "content": "我来挑战猜数字！"},
		]

	async def start_simulation(self, callback: Callable[[Event], Awaitable[None]]) -> None:
		for event in self.sample_events:
			await callback(event)
			await asyncio.sleep(1.0)