#Discord_bot.py reactions module

import json
import logging
import os
from types import MethodType

import discord

logger = logging.getLogger('helium_logger')


class Simple_Reactions:
	"""Reactions: react"""
	def initialize(self):
		txt_cmds = {}

		with open(os.path.join(os.path.dirname(__file__), 'reactions_data.json'), 'r') as f:
			reactions = json.load(f)

		for reaction in reactions:
			func = self.reaction_wrapper(reaction)
			txt_cmds[func] = reaction['commands']

		return txt_cmds
	
	@classmethod
	async def reaction(self, ctx, action_data, target=None):
		if target is None:
			if 'no_target' in action_data:
				action = action_data['no_target']
			else:
				await ctx.respond('You need to specify a target!')
				return
		elif target.id == ctx.author.id:
			if 'self_action' in action_data:
				action = action_data['self_action']
			else:
				await ctx.respond("You can't do that to yourself!")
				return
		else:
			if 'action' in action_data:
				action = action_data['action']
			else:
				await ctx.respond("You can't do that to someone else!")
				return

		swaps = {
			'{author}':ctx.author.display_name, 
			'{target}':target.display_name if target else ''
		}

		for k, v in swaps.items():
			action = action.replace(k, v)
		action = '*' + action + '*'
		await ctx.respond(action)

	def reaction_wrapper(self, action_data):
		async def reaction_cmd(ctx, target: discord.Member = None):
			await self.reaction(ctx, action_data, target)

		reaction_cmd.__name__ = action_data['name']
		reaction_cmd.__doc__ = action_data['desc']
		reaction_cmd = discord.option(
			name='target',
			description=action_data['arg_desc'],
		)(reaction_cmd)

		method = MethodType(reaction_cmd, self)
		setattr(self, action_data['name'], method)
		return method


module_class = Simple_Reactions
