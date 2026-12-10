import json
import pathlib
from collections.abc import Iterator

import pytest
import responses as rsps

from game_art.config import ProviderConfig, Settings, Target, model_choices
from game_art.errors import InputError, UpstreamError
from game_art.providers.base import SoundRequest
from game_art.providers.elevenlabs_sfx import ElevenLabsSFXProvider
from game_art.providers.registry import get_provider, get_sound_provider

BASE = "https://api.el.test/v1"


@pytest.fixture
def mocked() -> Iterator[rsps.RequestsMock]:
    with rsps.RequestsMock() as m:
        yield m


@pytest.fixture
def prov() -> ElevenLabsSFXProvider:
    return ElevenLabsSFXProvider("el", ProviderConfig(type="elevenlabs_sfx", base_url=BASE, timeout=5), "k")


def test_request_shape_and_audio_bytes(prov: ElevenLabsSFXProvider, mocked: rsps.RequestsMock) -> None:
    mocked.post(f"{BASE}/sound-generation", body=b"ID3fake", content_type="audio/mpeg")
    req = SoundRequest(prompt="bow twang", duration=0.5,
                       params={"output_format": "mp3_44100_128", "prompt_influence": 0.6})
    r = prov.sound(req, model="eleven_text_to_sound_v3")
    call = mocked.calls[0].request
    assert call.url == f"{BASE}/sound-generation?output_format=mp3_44100_128"
    assert call.headers["xi-api-key"] == "k"
    body = json.loads(call.body or b"{}")
    assert body == {"text": "bow twang", "duration_seconds": 0.5, "model_id": "eleven_text_to_sound_v3",
                    "loop": False, "prompt_influence": 0.6}
    assert r.data == b"ID3fake" and r.format == "mp3_44100_128" and r.seconds == 0.5


def test_default_format_is_mp3(prov: ElevenLabsSFXProvider, mocked: rsps.RequestsMock) -> None:
    mocked.post(f"{BASE}/sound-generation", body=b"x", content_type="audio/mpeg")
    assert prov.sound(SoundRequest(prompt="p", duration=1), model="m").format == "mp3_44100_128"


def test_json_instead_of_audio_is_upstream_error(prov: ElevenLabsSFXProvider, mocked: rsps.RequestsMock) -> None:
    mocked.post(f"{BASE}/sound-generation", json={"detail": "quota"})
    with pytest.raises(UpstreamError) as e:
        prov.sound(SoundRequest(prompt="p", duration=1), model="m")
    assert e.value.code == "not_audio" and "quota" in e.value.details["body"]


def test_http_error_keeps_body(prov: ElevenLabsSFXProvider, mocked: rsps.RequestsMock) -> None:
    mocked.post(f"{BASE}/sound-generation", status=401, json={"detail": {"message": "invalid key"}})
    with pytest.raises(UpstreamError) as e:
        prov.sound(SoundRequest(prompt="p", duration=1), model="m")
    assert e.value.code == "http_401" and "invalid key" in e.value.message


def _settings(tmp_path: pathlib.Path) -> Settings:
    return Settings(
        providers={"el": ProviderConfig(type="elevenlabs_sfx", base_url=BASE, api_key_env="EL_KEY"),
                   "oa": ProviderConfig(type="openai_compatible", base_url=BASE)},
        profiles={"text": [Target(provider="oa", model="t")], "sound": [Target(provider="el", model="s")]},
        comfy_root=tmp_path, config_dir=tmp_path, data_dir=tmp_path)


def test_registry_and_choices(tmp_path: pathlib.Path, monkeypatch: pytest.MonkeyPatch) -> None:
    s = _settings(tmp_path)
    monkeypatch.setenv("EL_KEY", "k")
    assert isinstance(get_sound_provider(s, "el"), ElevenLabsSFXProvider)
    with pytest.raises(InputError):
        get_sound_provider(s, "oa")
    with pytest.raises(InputError):
        get_provider(s, "el")
    assert model_choices(s) == ["text", "oa:t"]
    assert model_choices(s, sound=True) == ["sound", "el:s"]
