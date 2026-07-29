
import asyncio
import enum
import os
import sys
import time

import aiohttp
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

DEFAULT_CHAT_MODEL = "gpt-4o-mini"
DEFAULT_IMAGE_MODEL = "dall-e-3"


def _get_openai_api_key():
	return os.environ.get("CHAT_GPT_API_KEY") or os.environ.get("OPENAI_API_KEY") or _import_token_secret()


def _import_token_secret():
	try:
		from token_secret import CHAT_GPT_API_KEY
		return CHAT_GPT_API_KEY
	except ImportError:
		return None


class OpenAI:
	def initialize(self):
		self.api_key = _get_openai_api_key()
		if not self.api_key:
			raise RuntimeError(
				"OpenAI API key is not set. Provide CHAT_GPT_API_KEY or OPENAI_API_KEY, "
				"or define CHAT_GPT_API_KEY in token_secret.py."
			)

		self.chat_model = os.environ.get("OPENAI_CHAT_MODEL", DEFAULT_CHAT_MODEL)
		self.image_model = os.environ.get("OPENAI_IMAGE_MODEL", DEFAULT_IMAGE_MODEL)

		self.prompts_queue = []
		self.last_requests = {
			'chat/completions': {'requests': [], 'rate_limit': 20},
			'images/generations': {'requests': [], 'rate_limit': 50},
		}

	async def api_request(self, method, endpoint, json=None, data=None):
		url = f"https://api.openai.com/v1/{endpoint}"

		headers = {
			'Content-Type': 'application/json',
			'Authorization': f"Bearer {self.api_key}"
		}

		await self.get_session()

		if method == 'GET':
			async with self.session.get(url, headers=headers) as r:
				return await r.json()
		if method == 'POST':
			if data is not None:
				del headers['Content-Type']
			async with self.session.post(url, headers=headers, json=json, data=data) as r:
				return await r.json()

		raise ValueError(f'Invalid method: {method}')

	async def rate_limit(self, endpoint):
		bucket = endpoint.split('/')[0]
		if bucket == 'chat':
			bucket = 'chat/completions'
		elif bucket == 'images':
			bucket = 'images/generations'

		now = time.time()
		while len(self.last_requests[bucket]['requests']) > 0 and self.last_requests[bucket]['requests'][0] < now - 60:
			self.last_requests[bucket]['requests'].pop(0)

		while len(self.last_requests[bucket]['requests']) > self.last_requests[bucket]['rate_limit']:
			last = self.last_requests[bucket]['requests'].pop(0)
			await asyncio.sleep(last + 60 - now)

	async def run_completions(self):
		if len(self.prompts_queue) == 0:
			return

		endpoint = 'chat/completions'
		await self.rate_limit(endpoint)
		self.last_requests[endpoint]['requests'].append(time.time())

		queues, prompts = [], []
		for q, p in self.prompts_queue:
			queues.append(q)
			prompts.append(p)
		self.prompts_queue = []

		data = {
			'model': self.chat_model,
			'messages': [{'role': 'user', 'content': p} for p in prompts],
			'max_tokens': 2000,
		}

		r = await self.api_request('POST', endpoint, json=data)
		if r.get('error'):
			err = r['error']
			if err.get('code') == 'insufficient_quota':
				for que in queues:
					await que.put(OpenAiError.INSUFFICIENT_TOKEN)
				return
			for que in queues:
				await que.put({'error': err.get('message', 'OpenAI API error'), 'text': None})
			return

		choices = sorted(r.get('choices', []), key=lambda c: c['index'])
		for i, c in enumerate(choices):
			text = c.get('message', {}).get('content', '')
			await queues[i].put({'error': None, 'text': text})

	async def completion(self, prompt):
		que = asyncio.Queue(1)
		self.prompts_queue.append((que, prompt))
		await self.run_completions()
		c = await que.get()
		if c == OpenAiError.INSUFFICIENT_TOKEN:
			return {
				'error': "Sorry, but I now have to pay in order to bring back Helium's chatbot.\n"
				"Please consider donating if you wish to bring it back!",
				'text': None,
			}
		return c

	def _map_image_size(self, size):
		"""Map legacy square sizes to DALL-E 3 supported dimensions."""
		if size in (256, 512, 1024):
			return '1024x1024'
		if size in ('1024x1024', '1792x1024', '1024x1792'):
			return size
		raise ValueError('Size must be one of 256, 512, 1024 (mapped to 1024x1024 for DALL-E 3)')

	async def image_prompt(self, prompt, n=1, size=256):
		if n < 1 or n > 10:
			raise ValueError(f'n must be between 1 and 10, not {n}')

		mapped_size = self._map_image_size(size)
		endpoint = 'images/generations'
		await self.rate_limit(endpoint)
		self.last_requests[endpoint]['requests'].append(time.time())

		data = {
			'model': self.image_model,
			'prompt': prompt,
			'n': n,
			'size': mapped_size,
			'response_format': 'url',
		}

		r = await self.api_request('POST', endpoint, json=data)
		if r.get('error'):
			raise RuntimeError(r['error'].get('message', 'OpenAI image API error'))
		return r.get('data', [])

	async def image_variations(self, image, n=1, size=256):
		raise RuntimeError(
			'Image variations are no longer supported by OpenAI for new API keys. '
			'Use `.create_image` with a text prompt instead.'
		)


class OpenAiError(enum.Enum):
	INSUFFICIENT_TOKEN = 1
