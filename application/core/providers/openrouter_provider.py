"""OpenRouter Realtime provider (OpenAI Realtime-compatible WebSocket API)."""

from typing import Any, Optional

from .openai_provider import OpenAIProvider


OPENROUTER_REALTIME_URL = "wss://openrouter.ai/api/alpha/realtime"
OPENROUTER_DEFAULT_MODEL = "openai/gpt-realtime-2.1-mini"


class OpenRouterProvider(OpenAIProvider):
    """Talk to OpenRouter's Realtime endpoint with the OpenAI Realtime schema.

    OpenRouter relays OpenAI Realtime-compatible models (for example
    ``openai/gpt-realtime-2.1-mini``) over a single WebSocket endpoint. The
    event schema matches OpenAI's GA Realtime API, so the OpenAI provider's
    session setup, audio streaming and tool handling are reused.
    """

    def __init__(
        self,
        api_key: str,
        model: str = OPENROUTER_DEFAULT_MODEL,
        voice: Optional[str] = None,
    ):
        model = (model or "").strip() or OPENROUTER_DEFAULT_MODEL
        # OpenRouter model IDs are vendor-prefixed; accept a bare OpenAI model
        # name from .env as a convenience.
        if "/" not in model:
            model = f"openai/{model}"
        super().__init__(api_key=api_key, model=model, voice=voice)

    def get_provider_name(self) -> str:
        return "openrouter"

    def _get_websocket_uri(self) -> str:
        return f"{OPENROUTER_REALTIME_URL}?model={self.model}"

    def _get_initial_session_config(
        self, instructions: str, tools: list[dict], **kwargs
    ) -> dict[str, Any]:
        config = super()._get_initial_session_config(instructions, tools, **kwargs)
        # OpenRouter may route the model to Azure Voice Live, which rejects
        # audio.output.speed with unsupported_option (dropping the whole
        # session.update). OpenAI's default speed is 1.0, so omit it here.
        output = config.get("session", {}).get("audio", {}).get("output")
        if isinstance(output, dict):
            output.pop("speed", None)
        return config
