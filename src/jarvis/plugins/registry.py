from __future__ import annotations

from dataclasses import dataclass, field

from jarvis.plugins.base import Plugin, PluginContext


@dataclass(slots=True)
class PluginRegistry:
    plugins: dict[str, Plugin] = field(default_factory=dict)

    def register(self, plugin: Plugin) -> None:
        context = PluginContext(name=plugin.name, version="0.1.0")
        plugin.register(context)
        self.plugins[plugin.name] = plugin
