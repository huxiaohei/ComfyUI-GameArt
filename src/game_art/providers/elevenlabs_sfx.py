"""ElevenLabs 文字生成音效接口：POST <base_url>/sound-generation，返回音频的原始字节。"""
from __future__ import annotations

from typing import Any

import requests

from ..config import ProviderConfig
from ..errors import UpstreamError
from .base import SoundRequest, SoundResult

_BODY_LIMIT = 2000
DEFAULT_FORMAT = "mp3_44100_128"
_AUDIO_TYPES = ("audio/", "application/octet-stream")


class ElevenLabsSFXProvider:
    def __init__(self, name: str, config: ProviderConfig, api_key: str) -> None:
        self.name = name
        self.config = config
        self._api_key = api_key
        self._base = config.base_url.rstrip("/")

    def sound(self, req: SoundRequest, *, model: str) -> SoundResult:
        params = dict(req.params)
        fmt = str(params.pop("output_format", "") or DEFAULT_FORMAT)
        body: dict[str, Any] = {"text": req.prompt, "duration_seconds": req.duration, "model_id": model,
                                "loop": False, **params}
        try:
            resp = requests.post(f"{self._base}/sound-generation", params={"output_format": fmt},
                                 headers={"xi-api-key": self._api_key, "Content-Type": "application/json"},
                                 json=body, timeout=self.config.timeout)
        except requests.RequestException as e:
            raise UpstreamError("network_error", f"网络错误 ({self.name}): {e}", {"retryable": True}) from e
        if not resp.ok:
            retryable = resp.status_code == 429 or resp.status_code >= 500
            details: dict[str, Any] = {"status": resp.status_code, "body": resp.text[:_BODY_LIMIT]}
            if retryable:
                details["retryable"] = True
            raise UpstreamError(f"http_{resp.status_code}",
                                f"上游返回 HTTP {resp.status_code} ({self.name})：{resp.text[:300]}", details)
        ctype = resp.headers.get("Content-Type", "").lower()
        if not resp.content or not ctype.startswith(_AUDIO_TYPES):
            raise UpstreamError("not_audio", f"上游返回的不是音频（{ctype or '没有类型'}）",
                                {"body": resp.text[:_BODY_LIMIT]})
        raw = {"content_type": ctype, "bytes": len(resp.content),
               "request_id": resp.headers.get("request-id") or resp.headers.get("x-request-id")}
        return SoundResult(data=resp.content, format=fmt, seconds=req.duration, raw=raw)
