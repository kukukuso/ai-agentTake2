import os
import asyncio
import argparse
from typing import Dict, Any

from dotenv import load_dotenv

from ai_core import AICore
from audio_player import AudioPlayer
from simulator import Simulator
from barrage_listener import BarrageListener


load_dotenv()


async def handle_event(event: Dict[str, Any], ai: AICore, player: AudioPlayer) -> None:
	messages = ai.build_messages(event)
	text = ai.generate_text(messages)
	# Synthesize speech via Edge TTS
	audio_path = await ai.tts_edge_to_file(text)
	player.play(audio_path)


async def run_simulator() -> None:
	ai = AICore()
	player = AudioPlayer()
	sim = Simulator()
	await sim.start_simulation(lambda e: handle_event(e, ai, player))


async def run_douyin() -> None:
	room_url = os.getenv("DOUYIN_ROOM_URL")
	if not room_url:
		raise RuntimeError("DOUYIN_ROOM_URL is not set in .env")
	ai = AICore()
	player = AudioPlayer()
	listener = BarrageListener(room_url)
	await listener.start_listening(lambda e: handle_event(e, ai, player))


async def main() -> None:
	parser = argparse.ArgumentParser(description="AI 抖音弹幕游戏主持人")
	parser.add_argument("--source", choices=["sim", "dy"], required=True,
		help="数据源：sim=模拟器, dy=抖音直播")
	args = parser.parse_args()

	if args.source == "sim":
		await run_simulator()
	else:
		await run_douyin()


if __name__ == "__main__":
	asyncio.run(main())