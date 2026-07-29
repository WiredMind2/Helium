
import asyncio
import logging
import os
import sys
import time
from ollama import AsyncClient

logger = logging.getLogger('helium_logger')


class Ollama:
	def initialize(self):
		self.client = AsyncClient()
		self.MODEL = os.environ.get('HELIUM_OLLAMA_MODEL', 'llama3:instruct')

	async def start_server(self):
		logger.info('Started Ollama server')
		proc = await asyncio.create_subprocess_exec('ollama', 'serve', stdout=asyncio.subprocess.DEVNULL, stderr=asyncio.subprocess.DEVNULL)
		returncode = await proc.wait()
		logger.info('Ollama server stopped (return code=%d)', returncode)

	def match_refusal(self, answer):
		texts = [
			'I cannot provide', 
			'I cannot engage in aggressive behavior',
			'I cannot engage in abusive behavior',
			'I cannot generate content that is ',
			'I cannot continue this conversation'
		]
		for text in texts:
			if answer.startswith(text):
				return True
		return False

	# Completions
	async def completion(self, prompt):
		"""Bridge-style API matching Groq/OpenAI plugins (prompt string)."""
		messages = [{"role": "user", "content": prompt}]
		result = await self.completion_messages(messages)
		if isinstance(result, dict) and result.get('text'):
			return {'error': None, 'text': result['text']}
		return {'error': 'Ollama returned no text', 'text': None}

	async def completion_messages(self, messages):
		# if prompt.startswith('/'):
		# 	prompt = prompt[1:]

		response = await self.client.chat(model=self.MODEL, messages=messages)
		message = response['message']['content']
		if self.match_refusal(message):
			return {'text': "I'm not able to help with that request."}

		return {'text': message}
