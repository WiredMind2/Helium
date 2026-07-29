#Discord_bot.py mc logger module

import discord

import socket
import json
import sys
import os
import logging
import subprocess
import multiprocessing
logger = logging.getLogger('helium_logger')

class Minecraft:
	"""(Admin) Minecraft logger: mc"""
	def initialize(self):
		txt_cmds = {
			self.start_mc_log: ['start_mc_log'],
			self.stop_mc_log: ['stop_mc_log']
		}

		events = {
			'on_message': self.log_msg,
			'on_ready': self.mc_log_autoconnect
		}

		self.sock_addr = (
			os.environ.get('HELIUM_MC_SOCKET_HOST', 'localhost'),
			int(os.environ.get('HELIUM_MC_SOCKET_PORT', '14444')),
		)
		self.start_mc_bot = False
		self.mc_log_process = None

		if not hasattr(self, 'mc_log_channel'):
			self.mc_log_channel = None

		return txt_cmds, events

	def _terminate_mc_process(self):
		proc = self.mc_log_process
		self.mc_log_process = None
		if proc is None:
			return
		if not proc.is_alive():
			return
		logger.info('Stopping mc logger subprocess')
		proc.terminate()
		proc.join(timeout=5)
		if proc.is_alive():
			logger.warning('MC logger subprocess did not exit cleanly; killing')
			proc.kill()
			proc.join(timeout=2)

	async def mc_log_autoconnect(self):
		if not self.start_mc_bot:
			return
		if self.mc_log_channel is not None:
			try:
				channel = await self.fetch_channel(self.mc_log_channel)
			except Exception as e:
				logger.info(f'Channel not found: {self.mc_log_channel} - {e}')
			else:
				webhook = await self.get_webhook(channel)
				self.start_remote_process(webhook.url)

	async def log_msg(self, msg):
		if not self.start_mc_bot:
			return
		if self.mc_log_channel is None or msg.channel.id != self.mc_log_channel:
			return

		if len(msg.attachments) > 0:
			return

		if msg.type != discord.MessageType.default:
			return

		if msg.author.bot:
			return

		author = msg.author.display_name
		col_int = msg.author.color.value
		col = "#" + hex(col_int)[2:].upper()
		text = msg.clean_content

		if text != '':
			data = {
				'command': 'chat',
				'author': author,
				'col': col,
				'msg': text
			}
			data = json.dumps(data)

			sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
			try:
				try:
					sock.connect(self.sock_addr)
				except Exception:
					webhook = await self.get_webhook(msg.channel)
					self.start_remote_process(webhook.url)
					sock.connect(self.sock_addr)
				sock.sendall(bytes(data, encoding='utf-8'))
			except Exception as e:
				logger.warning(f'Error on log_msg: {e}')
			finally:
				sock.close()

	async def start_mc_log(self,
		ctx
		):
		"Starts the minecraft logger (admin only)"

		if not self.is_admin(ctx.author):
			await ctx.respond('This is an admin only command!')
			return

		perms = ctx.channel.permissions_for(ctx.guild.me)
		if not perms.manage_webhooks:
			await ctx.respond("I need the 'Manage Webhooks' permission to log Minecraft messages!")
			return

		self.mc_log_channel = ctx.channel.id

		await ctx.respond(f'Now logging channel {ctx.channel.name} on Minecraft!')

		sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
		try:
			sock.connect(self.sock_addr)
		except Exception:
			try:
				webhook = await self.get_webhook(ctx.channel)
				self.start_remote_process(webhook.url)
				sock.connect(self.sock_addr)
			except Exception as e:
				logger.warning(f'Error on start_mc_log: {e}')
		finally:
			sock.close()

	async def stop_mc_log(self,
		ctx
		):
		"Stops the minecraft logger (admin only)"

		if not self.is_admin(ctx.author):
			await ctx.respond('This is an admin only command!')
			return

		data = {
			'command': 'quit'
		}
		data = json.dumps(data)

		sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
		try:
			sock.connect(self.sock_addr)
			sock.sendall(bytes(data, encoding='utf-8'))
		except Exception as e:
			logger.warning(f'Error on stop_mc_log: {e}')
		finally:
			sock.close()

		self._terminate_mc_process()
		self.mc_log_channel = None
		await ctx.respond('Minecraft logger stopped.')

	def start_remote_process(self, webhook):
		if self.mc_log_process is not None and self.mc_log_process.is_alive():
			logger.info('MC logger subprocess already running')
			return

		logger.info('Starting mc bot process')
		proc = multiprocessing.Process(
			target=remote_process,
			args=(webhook,),
			daemon=True,
			name='helium-mc-logger',
		)
		proc.start()
		self.mc_log_process = proc

	def cleanup_mc_logger(self):
		"""Called on bot shutdown to avoid orphaned bridge processes (OPS-008)."""
		self._terminate_mc_process()


def remote_process(webhook):
	script = os.environ.get('HELIUM_MC_LOGGER_SCRIPT')
	if script:
		cmd_file_path = os.path.abspath(script)
	else:
		ext = 'sh' if sys.platform.startswith('linux') else 'bat'
		cmd_file_path = os.path.abspath(f'./start_mc_logger.{ext}')
	if not os.path.isfile(cmd_file_path):
		logger.error(
			'MC logger script not found at %s — set HELIUM_MC_LOGGER_SCRIPT',
			cmd_file_path,
		)
		return
	subprocess.run([cmd_file_path, webhook], shell=False)


module_class = Minecraft
