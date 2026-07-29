
import asyncio
import enum
import os
import sys
import time

from groq import AsyncGroq

import aiohttp
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

DEFAULT_GROQ_MODEL = "llama-3.1-8b-instant"


def _get_groq_api_key():
	return os.environ.get("GROQ_API_KEY") or _import_token_secret("GROQ_API_KEY")


def _import_token_secret(name):
	try:
		from token_secret import GROQ_API_KEY
		return GROQ_API_KEY
	except ImportError:
		return None


class Groq:
	def initialize(self):
		api_key = _get_groq_api_key()
		if not api_key:
			raise RuntimeError(
				"GROQ_API_KEY is not set. Provide it via environment or token_secret.py."
			)

		self.last_requests = {
			'completions': {'requests': [], 'rate_limit': 20},
			'images': {'requests': [], 'rate_limit': 50},
		}

		self.client = AsyncGroq(api_key=api_key)
		self.temperature = 0.0
		self.model = os.environ.get("GROQ_MODEL", DEFAULT_GROQ_MODEL)

	async def rate_limit(self, endpoint):  # Not used
		endpoint = endpoint.split('/')[0]
		now = time.time()
		while len(self.last_requests[endpoint]['requests']) > 0 and self.last_requests[endpoint]['requests'][0] < now - 60:
			self.last_requests[endpoint]['requests'].pop(0)

		while len(self.last_requests[endpoint]['requests']) > self.last_requests[endpoint]['rate_limit']:
			last = self.last_requests[endpoint]['requests'].pop(0)
			await asyncio.sleep(last + 60 - now)

	async def completion(self, prompt):
		try:
			chat_completion = await self.client.chat.completions.create(
				messages=[{"role": "user", "content": prompt}],
				model=self.model,
				temperature=self.temperature,
			)
			text = chat_completion.choices[0].message.content
			return {'error': None, 'text': text}
		except Exception as e:
			return {'error': f'Groq API error: {e}', 'text': None}
