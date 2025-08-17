import os
import json
import tempfile
from typing import Dict, Any, List, Optional
from http import HTTPStatus

import requests
from dotenv import load_dotenv

# Edge TTS is async
import asyncio
import edge_tts

import config


load_dotenv()


class AICore:
	"""Core AI logic: call DashScope (Qwen) for text; optional TTS via Edge TTS.

	This class focuses on stability: it uses DashScope HTTP API for chat text
	generation, then Edge TTS to synthesize audio.
	"""

	def __init__(self, model: str = "qwen-turbo") -> None:
		self.model = model
		self.api_key = (
			os.getenv("DASHSCOPE_API_KEY")
			or os.getenv("ALIYUN_API_KEY")
		)
		self.api_url = (
			"https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation"
		)
		if not self.api_key:
			raise RuntimeError(
				"DashScope API key not set. Please set DASHSCOPE_API_KEY or ALIYUN_API_KEY in .env"
			)

	@staticmethod
	def build_messages(event: Dict[str, Any]) -> List[Dict[str, str]]:
		"""Builds chat messages for Qwen using system prompt and event context."""
		type_str = event.get("type", "barrage")
		user_name = event.get("user") or event.get("nickname") or "观众"
		content = event.get("content", "")
		gift_name = event.get("gift_name", "")
		gift_count = event.get("gift_count")

		user_prompt_lines: List[str] = [
			f"事件类型: {type_str}",
			f"用户: {user_name}",
		]
		if content:
			user_prompt_lines.append(f"内容: {content}")
		if type_str == "gift":
			user_prompt_lines.append(f"礼物: {gift_name} x{gift_count or 1}")
			if gift_name in config.SPECIAL_GIFTS:
				user_prompt_lines.append("此礼物为特殊礼物，请升级感谢与互动热度。")

		user_prompt_lines.append("请以中文口语风格，简短两句内口播回应，并可顺势引导小游戏互动。")

		messages = [
			{"role": "system", "content": config.SYSTEM_PROMPT},
			{"role": "user", "content": "\n".join(user_prompt_lines)},
		]
		return messages

	def generate_text(self, messages: List[Dict[str, str]], *, timeout_sec: float = 20.0) -> str:
		"""Calls DashScope text generation (Qwen chat) and returns plain text.

		Robustly parses the response across possible schema variants.
		"""
		headers = {
			"Authorization": f"Bearer {self.api_key}",
			"Content-Type": "application/json",
		}
		payload = {
			"model": self.model,
			"input": {
				"messages": messages,
			},
		}
		resp = requests.post(self.api_url, headers=headers, json=payload, timeout=timeout_sec)
		if resp.status_code != HTTPStatus.OK:
			raise RuntimeError(
				f"DashScope error {resp.status_code}: {resp.text[:200]}"
			)
		data = resp.json()
		# Try parsing common shapes
		# 1) data["output"]["text"]
		text = (
			data.get("output", {}).get("text")
			or (data.get("output", {}).get("choices") or [{}])[0].get("message", {}).get("content")
			or (data.get("output", {}).get("choices") or [{}])[0].get("text")
			or data.get("output_text")
		)
		if not text:
			text = json.dumps(data, ensure_ascii=False)
		return text.strip()

	async def tts_edge_to_file(
		self,
		text: str,
		*,
		voice: Optional[str] = None,
		rate: Optional[str] = None,
		tmp_suffix: str = ".mp3",
	) -> str:
		"""Synthesize text to a local temp audio file using Edge TTS and return the path."""
		voice_to_use = voice or os.getenv("EDGE_TTS_VOICE") or config.VOICE_STYLE
		rate_to_use = rate or os.getenv("EDGE_TTS_RATE") or config.VOICE_RATE
		communicate = edge_tts.Communicate(text=text, voice=voice_to_use, rate=rate_to_use)
		fd, path = tempfile.mkstemp(prefix="ai_host_", suffix=tmp_suffix)
		os.close(fd)
		await communicate.save(path)
		return path