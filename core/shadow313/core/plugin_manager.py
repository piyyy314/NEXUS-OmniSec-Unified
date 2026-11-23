from __future__ import annotations

"""Manifest-verified plugin loading for Shadow313 NEXUS.

Plugin signatures use HMAC-SHA256. Set SHADOW313_PLUGIN_SECRET to a
random secret of at least 32 bytes and re-sign trusted plugins with
PluginManager.sign_plugin before loading them.
"""

import hashlib
import hmac
import importlib.util
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Any, Callable

PLUGIN_HOOKS = (
    "recon.post",
    "vuln.post",
    "exploit.pre",
    "network.post",
    "defense.post",
    "quantum.post",
    "alert.fire",
    "session.close",
)

_LOG = logging.getLogger(__name__)
_PLUGIN_NAME = re.compile(r"[A-Za-z0-9_-]{1,64}\\Z")


class PluginManager:
    def __init__(
        self,
        plugin_dir: str | Path | None = None,
        secret: str | bytes | None = None,
    ) -> None:
        configured_secret = secret or os.environ.get("SHADOW313_PLUGIN_SECRET")
        if isinstance(configured_secret, str):
            secret_bytes = configured_secret.encode("utf-8")
        elif isinstance(configured_secret, bytes):
            secret_bytes = configured_secret
        else:
            secret_bytes = b""

        if len(secret_bytes) < 32:
            raise ValueError(
                "Set SHADOW313_PLUGIN_SECRET to a random value of at least 32 bytes."
            )

        default_plugin_dir = Path(__file__).resolve().parents[1] / "plugins"
        self.plugin_dir = Path(plugin_dir or default_plugin_dir).expanduser().resolve()
        self.secret = secret_bytes
        self._plugins: dict[str, dict[str, Any]] = {}
        self._hooks: dict[str, list[Callable[[dict[str, Any]], Any]]] = {
            hook: [] for hook in PLUGIN_HOOKS
        }

    def _plugin_path(self, plugin_name: str) -> Path | None:
        if not isinstance(plugin_name, str) or not _PLUGIN_NAME.fullmatch(plugin_name):
            return None

        root = self.plugin_dir.resolve()
        candidate = (root / plugin_name).resolve()
        try:
            candidate.relative_to(root)
        except ValueError:
            return None

        if candidate == root or not candidate.is_dir():
            return None
        return candidate

    def load_all(self) -> int:
        if not self.plugin_dir.is_dir():
            return 0

        loaded = 0
        for directory in sorted(self.plugin_dir.iterdir()):
            if directory.is_dir() and (directory / "plugin.json").is_file():
                try:
                    loaded += int(self.load(directory.name))
                except (OSError, ValueError, json.JSONDecodeError):
                    _LOG.warning("Unable to load plugin %s", directory.name, exc_info=True)
        return loaded

    def load(self, plugin_name: str) -> bool:
        plugin_path = self._plugin_path(plugin_name)
        if plugin_path is None:
            return False

        manifest_path = (plugin_path / "plugin.json").resolve()
        signature_path = (plugin_path / "plugin.shadow313sig").resolve()
        if manifest_path.parent != plugin_path or signature_path.parent != plugin_path:
            return False
        if not manifest_path.is_file() or not signature_path.is_file():
            return False

        try:
            manifest_bytes = manifest_path.read_bytes()
            manifest = json.loads(manifest_bytes)
            signature = signature_path.read_text(encoding="utf-8").strip()
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            _LOG.warning("Plugin %s has an unreadable manifest or signature", plugin_name)
            return False

        expected = hmac.new(self.secret, manifest_bytes, hashlib.sha256).hexdigest()
        if not hmac.compare_digest(signature, expected):
            _LOG.warning("Plugin %s failed signature verification", plugin_name)
            return False

        hooks = manifest.get("hooks", [])
        if not isinstance(hooks, list) or any(
            not isinstance(hook, str) or hook not in self._hooks for hook in hooks
        ):
            return False

        for hook in hooks:
            self._hooks[hook].append(
                lambda data, name=plugin_name, registered_hook=hook:
                    self._dispatch(name, registered_hook, data)
            )

        self._plugins[plugin_name] = manifest
        return True

    def fire(self, hook: str, data: dict[str, Any]) -> list[Any]:
        results = []
        for handler in tuple(self._hooks.get(hook, [])):
            result = handler(data)
            if result is not None:
                results.append(result)
        return results

    def _dispatch(
        self,
        plugin_name: str,
        hook: str,
        data: dict[str, Any],
    ) -> Any | None:
        plugin_path = self._plugin_path(plugin_name)
        if plugin_path is None:
            return None

        analyzer_path = (plugin_path / "analyzer.py").resolve()
        if analyzer_path.parent != plugin_path or not analyzer_path.is_file():
            return None

        module_name = f"shadow313_plugin_{plugin_name.replace('-', '_')}"
        spec = importlib.util.spec_from_file_location(module_name, analyzer_path)
        if spec is None or spec.loader is None:
            return None

        module = importlib.util.module_from_spec(spec)
        sys.modules[module_name] = module
        try:
            spec.loader.exec_module(module)
            handler = getattr(module, "handle", None)
            if not callable(handler):
                return None
            return handler(hook, data)
        except Exception:
            _LOG.exception("Plugin %s failed while handling %s", plugin_name, hook)
            sys.modules.pop(module_name, None)
            return None

    def sign_plugin(self, plugin_name: str) -> str:
        plugin_path = self._plugin_path(plugin_name)
        if plugin_path is None:
            raise ValueError("Invalid plugin name or plugin directory.")

        manifest_path = (plugin_path / "plugin.json").resolve()
        if manifest_path.parent != plugin_path or not manifest_path.is_file():
            raise FileNotFoundError("Plugin manifest not found.")

        signature = hmac.new(
            self.secret,
            manifest_path.read_bytes(),
            hashlib.sha256,
        ).hexdigest()
        signature_path = plugin_path / "plugin.shadow313sig"
        signature_path.write_text(signature + "\\n", encoding="utf-8")
        os.chmod(signature_path, 0o600)
        return signature

    def list_plugins(self) -> list[dict[str, Any]]:
        return [
            {"name": name, "manifest": manifest}
            for name, manifest in self._plugins.items()
        ]
