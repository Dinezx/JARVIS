from __future__ import annotations

import json
import os
from pathlib import Path

from jarvis.models.schemas import Settings


def _parse_dotenv(path: Path) -> dict[str, str]:
    if not path.exists():
        return {}

    values: dict[str, str] = {}
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()

        if not key:
            continue
        if value and value[0] == value[-1] and value[0] in {'"', "'"}:
            value = value[1:-1]

        values[key] = value

    return values


def _load_file(path: Path) -> dict:
    if not path.exists():
        return {}
    if path.suffix.lower() in {".json"}:
        return json.loads(path.read_text(encoding="utf-8"))
    if path.suffix.lower() in {".yaml", ".yml"}:
        try:
            import yaml  # type: ignore
        except Exception:
            return {}
        return yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return {}


def load_settings(config_path: str | None = None) -> Settings:
    path = Path(config_path or os.getenv("JARVIS_CONFIG", "config/defaults.yaml"))
    raw = _load_file(path)
    provider = raw.setdefault("provider", {})

    dotenv_path = Path(os.getenv("JARVIS_DOTENV", ".env"))
    dotenv_values = _parse_dotenv(dotenv_path)

    for key, value in dotenv_values.items():
        if key not in os.environ:
            os.environ[key] = value

    def env(name: str) -> str | None:
        return os.getenv(name) or dotenv_values.get(name)

    env_provider = env("JARVIS_PROVIDER")
    env_model = env("JARVIS_PROVIDER_MODEL")
    env_api_key_env = env("JARVIS_PROVIDER_API_KEY_ENV")
    env_base_url = env("JARVIS_PROVIDER_BASE_URL")
    env_timeout = env("JARVIS_PROVIDER_TIMEOUT_SECONDS")
    env_config = env("JARVIS_CONFIG")

    if env_config and config_path is None:
        path = Path(env_config)
        raw = _load_file(path)
        provider = raw.setdefault("provider", {})
        dotenv_values = _parse_dotenv(Path(os.getenv("JARVIS_DOTENV", ".env")))

    if env_provider:
        provider["name"] = env_provider
    if env_model:
        provider["model"] = env_model
    if env_api_key_env:
        provider["api_key_env"] = env_api_key_env
    if env_base_url:
        provider["base_url"] = env_base_url
    if env_timeout:
        try:
            provider["timeout_seconds"] = int(env_timeout)
        except ValueError:
            pass

    if raw:
        return Settings.model_validate(raw)
    return Settings()
