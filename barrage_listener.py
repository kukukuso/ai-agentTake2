import asyncio
import os
from typing import Awaitable, Callable, Dict, Any

from dotenv import load_dotenv

load_dotenv()

# NOTE: Library interfaces can change between versions.
# This import name follows the package name; adjust if your version differs.
try:
	from douyin_barrage_grab import DouyinBarrageGrab  # type: ignore
except Exception as exc:  # pragma: no cover
	DouyinBarrageGrab = None  # type: ignore
	_import_error = exc
else:
	_import_error = None

Event = Dict[str, Any]


class BarrageListener:
	"""Listen to Douyin live room events via douyin-barrage-grab.

	This wraps the third-party grabber to a consistent async interface.
	"""

	def __init__(self, room_url: str) -> None:
		if DouyinBarrageGrab is None:
			raise RuntimeError(
				"Failed to import douyin-barrage-grab. Install it and ensure the API is compatible. "
				f"Underlying error: {_import_error}"
			)
		self.room_url = room_url
		self._grabber = DouyinBarrageGrab(room_url)

	async def start_listening(self, callback: Callable[[Event], Awaitable[None]]) -> None:
		"""Start listening and dispatch each event to the callback.

		The actual event schema depends on the library version. This function passes
		through the event data as-is, but also maps common fields to a unified shape
		when possible: type/content/user/gift_name/gift_count.
		"""
		async for raw in self._grabber.listen():  # type: ignore[attr-defined]
			event: Event = dict(raw) if isinstance(raw, dict) else {"raw": raw}
			# Heuristic normalization
			etype = event.get("type") or event.get("event_type") or event.get("msg_type")
			if not etype:
				if "gift" in str(event).lower():
					etype = "gift"
				elif "enter" in str(event).lower() or "entry" in str(event).lower():
					etype = "entry"
				else:
					etype = "barrage"
			event.setdefault("type", etype)
			# Common aliases
			if "content" not in event:
				for k in ("text", "comment", "message"):
					if k in event:
						event["content"] = event[k]
						break
			if "user" not in event:
				for k in ("user", "nickname", "username", "uid"):
					if k in event:
						event["user"] = event[k]
						break
			await callback(event)