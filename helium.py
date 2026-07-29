import classes
import bot_plugins
import bot_events
from log_formatter import setup_logs
import asyncio
import atexit
import json
import logging
import os
import shutil
import tempfile
from typing import Any

import aiohttp
import discord
from discord.ext import bridge, commands


# ARCH-003: Monkey-patch py-cord SlashCommand._check_required_params so bridge/prefix
# commands that omit ``self`` still pass internal validation. This is fragile across
# py-cord upgrades — lock the dependency version and document in README (Unit 6).
# Long-term: upstream fix or a thin registration wrapper instead of patching globals.
def _check_required_params(self, params: dict[str, Any]) -> Any:
    params = iter(params.items())
    # required_params = (
    #     ["self", "context"]
    #     if self.attached_to_group
    #     or self.cog
    #     or len(self.callback.__qualname__.split(".")) > 1
    #     else ["context"]
    # )
    required_params = (["context"])
    for p in required_params:
        try:
            next(params)
        except StopIteration:
            raise discord.ClientException(
                f'Callback for {self.name} command is missing "{p}" parameter.')

    return params


discord.commands.SlashCommand._check_required_params = _check_required_params

setup_logs()


logger = logging.getLogger('helium_logger')


class Bot(bridge.Bot, bot_events.Bot_Events, *bot_plugins.plugins):
    def __init__(self, admin=None, prefix=None):

        # Settings
        self.settings_path = os.path.abspath('bot_settings')
        self.import_settings()

        self.stopped = False
        self.session = None

        atexit.register(self.save_settings)

        # Prefix
        if prefix is None:
            # prefix = commands.when_mentioned_or('.', 'h.')
            prefix = ['.', 'h.']

        # Main bot instance
        intents = discord.Intents().all()

        # TODO - owner_id
        bridge.Bot.__init__(self, intents=intents,
                            command_prefix=prefix, help_command=None)
        self.help = self.help_cmd

        # Plugins:
        self.load_plugins()

        # Reassignment
        self.on_message = self.on_message_wrapper
        self.on_interaction = self.on_interaction_wrapper

        # Admin
        if not hasattr(self, 'admin'):
            if admin is not None:
                self.admin = admin
            else:
                raise ValueError(
                    "You must specify the admin's id at least once!")

        self.webhooks = {}
        if not hasattr(self, 'bot_mode'):
            self.bot_mode = []

    def load_plugins(self):
        self.registered_command = {}
        self.txt_cmds = {}
        self.events = {}
        self.plugins = bot_plugins.plugins

        for p in self.plugins:
            try:
                data = p.initialize(self)
            except Exception as e:
                logger.warning(f'Error while importing {p}: {e}')

            user_cmds, msg_cmds = [], []
            if isinstance(data, dict):
                p_txt_cmds, events = data, None
            elif isinstance(data, tuple):
                p_txt_cmds, events, *extra = data
                if extra:  # *... operator puts data in a list
                    user_cmds = extra.pop(0)
                if extra:
                    msg_cmds = extra.pop(0)

            plug_name = p.__doc__.split(':')[0].strip()
            plug_admin_only = plug_name.startswith('(Admin)')

            self.registered_command[p] = p_txt_cmds  # For help plugin

            # parent = p.__doc__.split(': ')[0] # TODO - Command groups?
            for cmd, keys in list(p_txt_cmds.items()):
                doc = cmd.__doc__ or 'No description'
                brief = doc.split(':')[0]
                kwargs = {
                    'name': keys[0],
                    'aliases': keys[1:],
                    # 'parent': parent,
                    'help': brief,
                    'brief': brief,
                    'description': brief
                }
                admin_only = plug_admin_only or (
                    '(admin only!)' in cmd.__doc__ if cmd.__doc__ is not None else False)

                if not admin_only and cmd.__doc__ is not None:
                    cmd = bridge.BridgeCommand(cmd, **kwargs)
                    try:
                        self.add_bridge_command(cmd)
                    except Exception as e:
                        logger.warning(
                            f'Error while registering bridge command: {kwargs} - {type(e)} - {e}')
                else:
                    # if admin_only:
                    # 	cmd = self.admin_check(cmd)

                    cmd = commands.Command(cmd, **kwargs)
                    # if admin_only:
                    # 	cmd = commands.check(lambda ctx: self.is_admin(ctx.message.author))(cmd)

                    try:
                        self.add_command(cmd)
                    except Exception as e:
                        logger.warning(
                            'Error while registering prefix command:', kwargs, type(e), e)

            self.txt_cmds |= p_txt_cmds

            for name, cmd in (user_cmds or {}).items():
                cmd = discord.UserCommand(cmd, name=name)
                try:
                    self.add_application_command(cmd)
                except Exception as e:
                    logger.warning(
                        f'Error while registering user command: {kwargs} - {type(e)} - {e}')
                    
            
            for name, cmd in (msg_cmds or {}).items():
                cmd = discord.MessageCommand(cmd, name=name)
                try:
                    self.add_application_command(cmd)
                except Exception as e:
                    logger.warning(
                        f'Error while registering user command: {kwargs} - {type(e)} - {e}')

            if events:
                for event, cb in events.items():
                    if event in self.events:
                        self.events[event].append(cb)
                    else:
                        self.events[event] = [cb]

        self.cmds = {k: cmd for cmd, keys in self.txt_cmds.items()
                     for k in keys}

    # Override context classes
    async def get_application_context(self, interaction, cls=classes.CustomBridgeApplicationContext):
        return await super().get_application_context(interaction, cls=cls)

    async def get_context(self, message, *, cls=classes.CustomBridgeExtContext):
        return await super().get_context(message, cls=cls)

    def is_admin(self, member: discord.Member | discord.User | int) -> bool:
        if isinstance(member, int):
            return hasattr(self, 'admin') and member == self.admin

        # Member is guild owner
        if isinstance(member, discord.Member) and member.id == member.guild.owner_id:
            return True

        if hasattr(self, 'admin') and member.id == self.admin:
            return True

        if not isinstance(member, discord.Member):
            return False

        perms = discord.Permissions.none()
        for role in member.roles:
            perms = perms + role.permissions

        if perms.administrator is True:
            return True

        return False

    def admin_check(self, func=None):
        return classes.custom_check(lambda ctx: self.is_admin(ctx.message.author), func)

    async def get_webhook(self, channel):
        c_id = channel.id
        if c_id in self.webhooks:
            hook = self.webhooks[c_id]
        else:
            try:
                hooks = await channel.webhooks()
            except discord.Forbidden:
                logger.error(f'Error while fetching webhooks: Forbidden')
                return None
            if len(hooks) > 0:
                hook = hooks[0]
            else:
                avatar = await self.user.avatar.read()
                try:
                    hook = await channel.create_webhook(
                        name="Helium",
                        avatar=avatar,
                        reason="Necessary to enable Helium's bot mode"
                    )
                except discord.Forbidden:
                    logger.error(f'Error while creating webhook: Forbidden')
                    return None
                except discord.HTTPException as e:  # HTTPException
                    logger.error(
                        f"Error while creating webhook: HTTPException - {e}")
                    return None
                else:
                    logger.info(
                        f'Created a webhook in channel {channel.name}, guild {channel.guild.name}')
            self.webhooks[c_id] = hook
        return hook

    async def get_session(self, close=False):
        if close:
            if self.session is not None and self.session.closed is False:
                await self.session.close()
            self.session = None
        else:
            if self.session is None or self.session.closed is True:
                timeout = aiohttp.ClientTimeout(total=60)
                self.session = aiohttp.ClientSession(timeout=timeout)
        return self.session

    async def close(self):
        """Graceful shutdown: HTTP session, MC logger subprocess, then discord client."""
        if self.session is not None and not self.session.closed:
            await self.session.close()
            self.session = None

        cleanup = getattr(self, 'cleanup_mc_logger', None)
        if callable(cleanup):
            cleanup()

        self.save_settings()
        await bridge.Bot.close(self)

    def _normalize_settings(self, data: dict[str, Any]) -> dict[str, Any]:
        if 'user_levels' in data and isinstance(data['user_levels'], dict):
            data['user_levels'] = {
                int(uid): xp for uid, xp in data['user_levels'].items()
            }

        if 'choices_data' in data and isinstance(data['choices_data'], dict):
            choices = {}
            for mid, choice in data['choices_data'].items():
                choice = dict(choice)
                choice['id'] = int(choice['id'])
                choice['guild'] = int(choice['guild'])
                choice['channel'] = int(choice['channel'])
                for reaction in choice.get('reactions', []):
                    reaction['role'] = int(reaction['role'])
                choices[int(mid)] = choice
            data['choices_data'] = choices

        for key in ('married_users', 'marry_requests', 'adopted_users', 'adopt_requests'):
            if key not in data or not isinstance(data[key], dict):
                continue
            normalized = {}
            for raw_key, value in data[key].items():
                kid = int(raw_key)
                if isinstance(value, list):
                    normalized[kid] = [int(v) for v in value]
                elif isinstance(value, (int, str)):
                    normalized[kid] = int(value)
                else:
                    normalized[kid] = value
            data[key] = normalized

        return data

    def _restore_settings_backup(self):
        backup_path = self.settings_path + '.bak'
        if not os.path.exists(backup_path):
            logger.error('No bot_settings backup available to restore')
            return

        try:
            shutil.copy2(backup_path, self.settings_path)
            logger.info('Restored bot_settings from backup')
            self.import_settings(from_backup=True)
        except OSError as e:
            logger.error('Failed to restore bot_settings backup: %s', e)

    def import_settings(self, from_backup=False):
        if not os.path.exists(self.settings_path):
            return

        try:
            with open(self.settings_path, 'r') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            logger.error('Corrupt bot_settings JSON: %s', e, exc_info=True)
            if not from_backup:
                self._restore_settings_backup()
            return
        except OSError as e:
            logger.error('Error reading bot_settings: %s', e, exc_info=True)
            return

        data = self._normalize_settings(data)
        for k, v in data.items():
            setattr(self, k, v)

    def save_settings(self):
        if self.stopped is True:
            return

        keys = [
            'parrot_list',
            'banned_list',
            'prefix',
            'admin',
            'bot_mode',
            'married_users',
            'marry_requests',
            'adopted_users',
            'adopt_requests',
            'mc_log_channel',
            'chat_channels',
            'user_levels',
            'choices_data',
        ]

        data = {}
        for k in keys:
            if hasattr(self, k):
                data[k] = getattr(self, k)

        settings_dir = os.path.dirname(self.settings_path) or '.'
        if os.path.exists(self.settings_path):
            try:
                shutil.copy2(self.settings_path, self.settings_path + '.bak')
            except OSError as e:
                logger.warning('Could not back up bot_settings: %s', e)

        fd, tmp_path = tempfile.mkstemp(
            dir=settings_dir,
            prefix='.bot_settings_',
            suffix='.tmp',
        )
        try:
            with os.fdopen(fd, 'w') as f:
                json.dump(data, f, indent=4)
            os.replace(tmp_path, self.settings_path)
            try:
                os.chmod(self.settings_path, 0o600)
            except OSError as e:
                logger.warning('Could not set bot_settings permissions: %s', e)
        except OSError:
            if os.path.exists(tmp_path):
                os.unlink(tmp_path)
            logger.error('Failed to save bot_settings', exc_info=True)
            raise

        self.stopped = True
        logger.info('Saved settings!')

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.save_settings()


def _load_discord_token() -> str:
    token = os.environ.get('DISCORD_TOKEN')
    if token:
        return token
    from token_secret import helium
    return helium


def _load_super_admin_id() -> int:
    admin = os.environ.get('HELIUM_SUPER_ADMIN')
    if admin is not None:
        return int(admin)
    from token_secret import will_i_am_id
    return will_i_am_id


if __name__ == "__main__":
    token = _load_discord_token()
    admin = _load_super_admin_id()

    logger.info('Starting Helium')

    with Bot(admin) as c:
        c.run(token)
