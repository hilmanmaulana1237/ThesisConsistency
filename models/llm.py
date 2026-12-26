from __future__ import annotations

import json
import logging
import time
from typing import Any, Callable, TypeVar

from google import genai
from google.genai import errors as genai_errors
from google.genai import types
from pydantic import BaseModel, ValidationError

from config import get_settings

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)


class LLMServiceError(RuntimeError):
    """Base error for centralized Gemini LLM client failures."""


class LLMConfigurationError(LLMServiceError):
    """Raised when GEMINI_API_KEY or model configuration is missing."""


class LLMRateLimitError(LLMServiceError):
    """Raised when Gemini API returns 429 or quota exhaustion."""


class LLMTimeoutError(LLMServiceError):
    """Raised when Gemini API request times out."""


class LLMStructuredOutputError(LLMServiceError):
    """Raised when Gemini returns invalid JSON or schema-incompatible payload after retries."""


class GeminiLLMService:
    """Centralized Google Gemini API client using google-genai SDK."""

    def __init__(self, api_key: str | None = None, model_name: str | None = None) -> None:
        settings = get_settings()
        self._api_key = (api_key if api_key is not None else settings.gemini_api_key).strip()
        self.model_name = (model_name or settings.active_gemini_model).strip()
        self.timeout_seconds = settings.llm_timeout_seconds
        self.max_retries = max(0, settings.llm_max_retries)
        self._client: genai.Client | None = None

    @property
    def client(self) -> genai.Client:
        if not self._api_key:
            raise LLMConfigurationError(
                "GEMINI_API_KEY belum dikonfigurasi. Isi GEMINI_API_KEY pada file .env."
            )
        if self._client is None:
            http_options = types.HttpOptions(timeout=int(self.timeout_seconds * 1000))
            self._client = genai.Client(api_key=self._api_key, http_options=http_options)
        return self._client

    def _handle_api_exception(self, exc: Exception) -> LLMServiceError:
        msg = str(exc)
        lowered = msg.lower()
        if isinstance(exc, TimeoutError) or "timeout" in lowered or "timed out" in lowered:
            return LLMTimeoutError(
                "Permintaan ke layanan Gemini melebihi batas waktu. Silakan coba lagi."
            )
        if isinstance(exc, genai_errors.APIError):
            code = getattr(exc, "code", None)
            if code == 429 or "quota" in lowered or "rate" in lowered or "resource_exhausted" in lowered:
                return LLMRateLimitError(
                    "Kuota atau batas permintaan Gemini API tercapai sementara. Tunggu sejenak lalu ulangi."
                )
            if code in (401, 403) or "api key" in lowered or "permission" in lowered:
                return LLMConfigurationError(
                    "Autentikasi Gemini API gagal. Periksa nilai GEMINI_API_KEY pada file .env."
                )
            return LLMServiceError(f"Kesalahan layanan Gemini API (kode {code}): {msg}")
        return LLMServiceError(f"Gagal memanggil layanan Gemini API: {msg}")

    def generate_structured(
        self,
        prompt: str,
        response_schema: type[T],
        system_instruction: str | None = None,
        temperature: float = 0.1,
    ) -> T:
        """Call Gemini and validate JSON output against a Pydantic model with bounded retries."""
        last_error: Exception | None = None
        current_prompt = prompt

        for attempt in range(self.max_retries + 1):
            try:
                config = types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                    response_mime_type="application/json",
                    response_schema=response_schema,
                )
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=current_prompt,
                    config=config,
                )
                raw_text = (response.text or "").strip()
                if not raw_text:
                    raise LLMStructuredOutputError("Model mengembalikan respons JSON kosong.")
                parsed_json = json.loads(raw_text)
                return response_schema.model_validate(parsed_json)
            except (json.JSONDecodeError, ValidationError, LLMStructuredOutputError) as val_err:
                last_error = val_err
                logger.warning(
                    "Structured output validation failed (attempt %d/%d): %s",
                    attempt + 1,
                    self.max_retries + 1,
                    val_err,
                )
                current_prompt = (
                    f"{prompt}\n\n"
                    f"PERBAIKAN FORMAT: Respons sebelumnya tidak sesuai schema JSON ({val_err}). "
                    "Kembalikan HANYA JSON valid yang sesuai schema."
                )
            except Exception as exc:
                mapped = self._handle_api_exception(exc)
                last_error = mapped
                if isinstance(mapped, LLMConfigurationError):
                    raise mapped from exc
                if attempt < self.max_retries:
                    time.sleep(min(2.0 * (attempt + 1), 5.0))
                else:
                    raise mapped from exc

        raise LLMStructuredOutputError(
            f"Respons AI tidak dapat divalidasi ke struktur JSON setelah {self.max_retries + 1} percobaan: {last_error}"
        )

    def generate_text(
        self,
        prompt: str,
        system_instruction: str | None = None,
        temperature: float = 0.2,
    ) -> str:
        """Generate plain text response with bounded retries."""
        last_error: Exception | None = None
        for attempt in range(self.max_retries + 1):
            try:
                config = types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=temperature,
                )
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=prompt,
                    config=config,
                )
                return (response.text or "").strip()
            except Exception as exc:
                mapped = self._handle_api_exception(exc)
                last_error = mapped
                if isinstance(mapped, LLMConfigurationError):
                    raise mapped from exc
                if attempt < self.max_retries:
                    time.sleep(min(2.0 * (attempt + 1), 5.0))
                else:
                    raise mapped from exc
        raise LLMServiceError(str(last_error))

    def run_with_tools(
        self,
        user_prompt: str,
        tool_declarations: list[dict[str, Any]],
        tool_registry: dict[str, Callable[..., dict[str, Any]]],
        system_instruction: str | None = None,
        max_tool_rounds: int = 4,
    ) -> tuple[str, list[str]]:
        """Execute a controlled Gemini function-calling loop with strict tool allowlist validation."""
        used_tools: list[str] = []
        declarations = [
            types.FunctionDeclaration(
                name=item["name"],
                description=item["description"],
                parameters_json_schema=item["parameters"],
            )
            for item in tool_declarations
        ]
        tools_config = [types.Tool(function_declarations=declarations)]
        config = types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.2,
            tools=tools_config,
        )

        contents: list[Any] = [types.Content(role="user", parts=[types.Part.from_text(text=user_prompt)])]

        for _ in range(max_tool_rounds):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=contents,
                    config=config,
                )
            except Exception as exc:
                raise self._handle_api_exception(exc) from exc

            function_calls = getattr(response, "function_calls", None) or []
            if not function_calls:
                return (response.text or "").strip(), used_tools

            if response.candidates and response.candidates[0].content:
                contents.append(response.candidates[0].content)

            tool_response_parts: list[types.Part] = []
            for call in function_calls:
                tool_name = str(getattr(call, "name", "") or "")
                raw_args = dict(getattr(call, "args", None) or {})
                if tool_name not in tool_registry:
                    tool_result: dict[str, Any] = {
                        "error": f"Tool '{tool_name}' tidak terdaftar pada whitelist Thesis Consistency Checker."
                    }
                else:
                    try:
                        used_tools.append(tool_name)
                        tool_result = tool_registry[tool_name](**raw_args)
                    except TypeError as arg_err:
                        tool_result = {"error": f"Argumen tool '{tool_name}' tidak valid: {arg_err}"}
                    except Exception as exec_err:
                        tool_result = {"error": f"Eksekusi tool '{tool_name}' gagal: {exec_err}"}

                tool_response_parts.append(
                    types.Part.from_function_response(
                        name=tool_name,
                        response=tool_result,
                    )
                )

            contents.append(types.Content(role="user", parts=tool_response_parts))

        # Final synthesis pass without further tool calls
        try:
            final_res = self.client.models.generate_content(
                model=self.model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    temperature=0.2,
                ),
            )
            return (final_res.text or "").strip(), used_tools
        except Exception as exc:
            raise self._handle_api_exception(exc) from exc


_singleton_service: GeminiLLMService | None = None


def get_llm_service() -> GeminiLLMService:
    global _singleton_service
    if _singleton_service is None:
        _singleton_service = GeminiLLMService()
    return _singleton_service
