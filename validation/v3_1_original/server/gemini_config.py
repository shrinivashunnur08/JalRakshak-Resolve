"""Single, explicit Gemini route selection for all JalRakshak model calls.

No network call occurs when importing this module. Client creation requires a
supported Google Gen AI SDK in the caller's Python environment.
"""
from __future__ import annotations
import os
from dataclasses import dataclass
from typing import Mapping

TRUE_VALUES = {"true", "1", "yes", "on"}


class GeminiConfigurationError(ValueError):
    pass


@dataclass(frozen=True)
class GeminiRoute:
    provider: str
    api_version: str
    model_live: str
    model_reasoning: str
    project: str | None = None
    location: str | None = None

    @property
    def configured(self) -> bool:
        return self.provider != "offline"


def _flag(value: str | None) -> bool:
    return str(value or "").strip().lower() in TRUE_VALUES


def select_route(env: Mapping[str, str] | None = None) -> GeminiRoute:
    env = os.environ if env is None else env
    preference = (env.get("GEMINI_PROVIDER") or "auto").strip().lower()
    if preference not in ("auto", "developer", "enterprise", "vertex_legacy", "offline"):
        raise GeminiConfigurationError("GEMINI_PROVIDER must be auto, developer, enterprise, vertex_legacy or offline")
    if preference == "auto":
        if _flag(env.get("GOOGLE_GENAI_USE_ENTERPRISE")):
            provider = "enterprise"
        elif _flag(env.get("GOOGLE_GENAI_USE_VERTEXAI")):
            provider = "vertex_legacy"
        elif env.get("GEMINI_API_KEY", "").strip():
            provider = "developer"
        else:
            provider = "offline"
    else:
        provider = preference
    project = env.get("GOOGLE_CLOUD_PROJECT", "").strip() or None
    location = env.get("GOOGLE_CLOUD_LOCATION", "").strip() or "us-central1"
    if provider == "developer" and not env.get("GEMINI_API_KEY", "").strip():
        raise GeminiConfigurationError("Developer API selected, but GEMINI_API_KEY is missing")
    if provider in ("enterprise", "vertex_legacy") and not project:
        raise GeminiConfigurationError("Google Cloud route selected, but GOOGLE_CLOUD_PROJECT is missing")
    version = ((env.get("GEMINI_DEVELOPER_API_VERSION") or "v1beta") if provider == "developer"
               else (env.get("GEMINI_CLOUD_API_VERSION") or "v1"))
    return GeminiRoute(provider=provider, api_version=version,
                       model_live=env.get("GEMINI_LIVE_MODEL", "gemini-3.8-live"),
                       model_reasoning=env.get("GEMINI_REASONING_MODEL", "gemini-3.8-flash"),
                       project=project if provider in ("enterprise", "vertex_legacy") else None,
                       location=location if provider in ("enterprise", "vertex_legacy") else None)


def create_client(route: GeminiRoute | None = None):
    """Create SDK client with *explicit* supported route and API version.

    No route fallback is made automatically: hiding an inaccessible Enterprise
    route behind a Developer key would create misleading compliance evidence.
    """
    route = route or select_route()
    if not route.configured:
        raise GeminiConfigurationError("Gemini is offline; configure .env before an external model call")
    from google import genai
    from google.genai import types
    options = types.HttpOptions(api_version=route.api_version)
    if route.provider == "developer":
        return genai.Client(api_key=os.environ["GEMINI_API_KEY"], http_options=options)
    if route.provider == "enterprise":
        return genai.Client(enterprise=True, project=route.project, location=route.location, http_options=options)
    return genai.Client(vertexai=True, project=route.project, location=route.location, http_options=options)
