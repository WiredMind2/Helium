# Discord_bot.py translate module

from discord.commands import Option
import logging
logger = logging.getLogger('helium_logger')

_TRANSLATE_AVAILABLE = False
Translator = None
LANGUAGES = {}

try:
    from googletrans import Translator as _GoogleTranslator, LANGUAGES as _LANGUAGES
    Translator = _GoogleTranslator
    LANGUAGES = _LANGUAGES
    _TRANSLATE_AVAILABLE = True
except ImportError:
    logger.info(
        'Translate plugin skipped: googletrans is not installed (optional dependency). '
        'Install googletrans==4.0.0-rc1 to enable .translate / .uh commands.'
    )


if _TRANSLATE_AVAILABLE:

    class Translate:
        """Translate: trans"""

        def initialize(self):
            txt_cmds = {
                self.translate: ['translate', 'uh', 'huh']
            }
            self.translator = Translator()

            return txt_cmds

        async def translate(self,
                            ctx,
                            txt: Option(
                                str,
                                "The text you want to translate",
                                name="msg",
                                default=""),
                            ):
            "Translate a message or a text:\n > .uh J'aime les pâtes!"

            msg = ctx.message
            if txt != "":
                orig = txt
            elif msg.reference is not None and msg.reference.resolved is not None and hasattr(msg.reference.resolved, 'content') and msg.reference.resolved.content is not None:
                orig = msg.reference.resolved.content
            else:
                await ctx.respond('You must specify a text or a message to translate!')
                return

            logger.info(f'Translating {orig}')
            try:
                trans = self.translator.translate(text=orig)
            except Exception as e:
                logger.warning(f'Error while translating {orig}: {e}')
                await ctx.respond(f'Internal error while translating:sob:')
            else:
                await ctx.respond(f'From {LANGUAGES[trans.src].capitalize()}: {trans.text}')

    module_class = Translate
