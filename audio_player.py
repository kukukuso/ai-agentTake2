import os
import subprocess
from typing import Optional

import sounddevice as sd
import soundfile as sf
from playsound import playsound as playsound_blocking


class AudioPlayer:
	"""Simple audio playback utility for macOS.

	- First tries macOS `afplay` for best compatibility
	- Falls back to Python sounddevice/soundfile playback (WAV/AIFF/FLAC)
	- Finally falls back to playsound for formats like MP3 if needed
	"""

	def __init__(self, output_device_name: Optional[str] = None) -> None:
		self.output_device_name = output_device_name  # If None, use system default

	def _play_with_afplay(self, file_path: str) -> bool:
		try:
			# afplay uses system default output device. Configure BlackHole via macOS.
			result = subprocess.run([
				"afplay",
				file_path,
			], check=False)
			return result.returncode == 0
		except FileNotFoundError:
			return False

	def _play_with_sounddevice(self, file_path: str) -> bool:
		try:
			data, fs = sf.read(file_path, dtype='float32')
			# If a device name is provided, map to index
			device = None
			if self.output_device_name:
				for idx, info in enumerate(sd.query_devices()):
					if self.output_device_name in info.get('name', ''):
						device = idx
						break
			sd.play(data, fs, device=device)
			sd.wait()
			return True
		except Exception:
			return False

	def _play_with_playsound(self, file_path: str) -> bool:
		try:
			playsound_blocking(file_path)
			return True
		except Exception:
			return False

	def play(self, file_path: str, delete_after: bool = True) -> None:
		if not os.path.exists(file_path):
			raise FileNotFoundError(file_path)
		played = self._play_with_afplay(file_path)
		if not played:
			played = self._play_with_sounddevice(file_path)
		if not played:
			played = self._play_with_playsound(file_path)
		if delete_after:
			try:
				os.remove(file_path)
			except OSError:
				pass