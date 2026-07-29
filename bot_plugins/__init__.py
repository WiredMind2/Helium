import logging

from .manifest import PluginRegistry, load_production_plugins

logger = logging.getLogger('helium_logger')

registry = PluginRegistry()


def import_plugins(reload=False):
	if __package__ is None:
		return []
	if reload:
		registry.clear()
	return load_production_plugins(__package__, registry=registry)


plugins = import_plugins()
