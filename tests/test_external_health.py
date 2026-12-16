import json
import sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from jose_wipes.integrations.external_health import _metadata_timestamp, probe_external_health
from jose_wipes.integrations.health_check import check_higgsfield, check_openai
from jose_wipes.integrations.higgsfield_api import HiggsfieldAuthOutcome, HiggsfieldAuthProbeResult


def test_elevenlabs_failure_blocks_narrated_job_submission() -> None:
    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(False, "unavailable"),
    ):
        health = probe_external_health()

    assert health.ready_for_submit is False


def test_known_higgsfield_credit_failure_blocks_submission(tmp_path) -> None:
    failed_at = datetime.now(timezone.utc)
    failed_job = tmp_path / "failed"
    failed_job.mkdir()
    (failed_job / "metadata.json").write_text(
        json.dumps(
            {
                "status": "failed",
                "failed_service": "higgsfield",
                "failure_code": "insufficient_credits",
                "user_message": "Sem créditos Higgsfield.",
                "updated_at": failed_at.isoformat(),
                "request": {"video_model": "kling_3_0"},
            }
        ),
        encoding="utf-8",
    )

    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "auth only"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "ok"),
    ):
        health = probe_external_health(jobs_dir=tmp_path)

    higgsfield = health.services["higgsfield_auth"]
    assert health.ready_for_submit is False
    assert higgsfield.ok is False
    assert higgsfield.auth_confirmed is True
    assert higgsfield.submit_confirmed is True
    assert higgsfield.render_confirmed is False
    assert higgsfield.reason == "insufficient_credits"


def test_later_higgsfield_success_clears_credit_failure(tmp_path) -> None:
    failed_at = datetime.now(timezone.utc)
    failed_job = tmp_path / "failed"
    failed_job.mkdir()
    (failed_job / "metadata.json").write_text(
        json.dumps(
            {
                "status": "failed",
                "failed_service": "higgsfield",
                "failure_code": "insufficient_credits",
                "updated_at": failed_at.isoformat(),
                "request": {"video_model": "kling_3_0"},
            }
        ),
        encoding="utf-8",
    )
    completed_job = tmp_path / "completed"
    completed_job.mkdir()
    (completed_job / "metadata.json").write_text(
        json.dumps(
            {
                "status": "completed",
                "updated_at": (failed_at + timedelta(minutes=1)).isoformat(),
                "request": {"video_model": "kling_3_0"},
            }
        ),
        encoding="utf-8",
    )

    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "auth only"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "ok"),
    ):
        health = probe_external_health(jobs_dir=tmp_path)

    assert health.ready_for_submit is True
    assert health.services["higgsfield_auth"].auth_confirmed is True
    assert health.services["higgsfield_auth"].reason == "auth_confirmed"


def test_expired_higgsfield_credit_failure_does_not_block_submission(tmp_path) -> None:
    failed_job = tmp_path / "failed"
    failed_job.mkdir()
    (failed_job / "metadata.json").write_text(
        json.dumps(
            {
                "status": "failed",
                "failed_service": "higgsfield",
                "failure_code": "insufficient_credits",
                "updated_at": "2020-01-01T00:00:00+00:00",
                "request": {"video_model": "kling_3_0"},
            }
        ),
        encoding="utf-8",
    )

    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "auth only"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "ok"),
    ):
        health = probe_external_health(jobs_dir=tmp_path)

    assert health.ready_for_submit is True
    assert health.services["higgsfield_auth"].auth_confirmed is True
    assert health.services["higgsfield_auth"].reason == "auth_confirmed"


def test_provider_probes_are_cached() -> None:
    with patch(
        "jose_wipes.integrations.external_health._probe_cache",
        None,
    ), patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ) as ffmpeg, patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ) as openai, patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "ok"),
    ) as higgsfield, patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "ok"),
    ) as elevenlabs, patch(
        "jose_wipes.integrations.external_health.time.monotonic",
        side_effect=[100.0, 101.0],
    ):
        probe_external_health(use_cached_probes=True)
        probe_external_health(use_cached_probes=True)

    assert ffmpeg.call_count == 1
    assert openai.call_count == 1
    assert higgsfield.call_count == 1
    assert elevenlabs.call_count == 1


def test_openai_health_uses_non_generative_model_lookup() -> None:
    model = SimpleNamespace(id="gpt-4.1-mini")
    client = MagicMock()
    client.models.retrieve.return_value = model
    openai = SimpleNamespace(OpenAI=MagicMock(return_value=client))

    with patch("jose_wipes.integrations.health_check.OPENAI_API_KEY", "test-key"), patch(
        "jose_wipes.integrations.health_check.OPENAI_PLANNER_MODEL",
        "gpt-4.1-mini",
    ), patch.dict(sys.modules, {"openai": openai}):
        ok, message = check_openai()

    assert ok is True
    assert message == "gpt-4.1-mini: acesso confirmado"
    client.models.retrieve.assert_called_once_with("gpt-4.1-mini")


def _check_higgsfield_with_probe(probe: HiggsfieldAuthProbeResult) -> tuple[bool, str]:
    with patch("jose_wipes.integrations.health_check.HF_API_KEY", "test-key"), patch(
        "jose_wipes.integrations.health_check.HF_API_SECRET",
        "test-secret",
    ), patch("jose_wipes.integrations.higgsfield_api.probe_higgsfield_auth", return_value=probe):
        return check_higgsfield()


def test_higgsfield_health_confirms_authentication_with_provider() -> None:
    ok, message = _check_higgsfield_with_probe(
        HiggsfieldAuthProbeResult(HiggsfieldAuthOutcome.AUTHENTICATED, "HTTP 404: not found")
    )

    assert ok is True
    assert message == "Autenticacao confirmada"


def test_higgsfield_health_reports_rejected_credentials() -> None:
    ok, message = _check_higgsfield_with_probe(
        HiggsfieldAuthProbeResult(HiggsfieldAuthOutcome.UNAUTHORIZED, "HTTP 401: Invalid API key")
    )

    assert ok is False
    assert message == "Erro: HTTP 401: Invalid API key"


def test_higgsfield_health_skips_provider_call_without_credentials() -> None:
    probe = MagicMock()
    with patch("jose_wipes.integrations.health_check.HF_API_KEY", ""), patch(
        "jose_wipes.integrations.health_check.HF_API_SECRET",
        "",
    ), patch("jose_wipes.integrations.higgsfield_api.probe_higgsfield_auth", probe):
        ok, message = check_higgsfield()

    assert ok is False
    assert message == "Credenciais nao configuradas"
    probe.assert_not_called()


def test_rejected_higgsfield_credentials_surface_classified_reason() -> None:
    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(False, "Erro: HTTP 401: Invalid API key"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "ok"),
    ):
        health = probe_external_health()

    higgsfield = health.services["higgsfield_auth"]
    assert higgsfield.ok is False
    assert higgsfield.auth_confirmed is False
    assert higgsfield.reason == "auth_invalid"
    assert "Invalid API key" not in higgsfield.message


def test_external_health_hides_provider_error_details() -> None:
    signed_url = "https://upload.example.com/private-signature"
    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(False, f"Erro: request failed at {signed_url}"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(False, f"Erro: upload failed at {signed_url}"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(False, f"Erro: request failed at {signed_url}"),
    ):
        health = probe_external_health()

    for name in ("openai", "higgsfield_auth", "elevenlabs"):
        assert signed_url not in health.services[name].message


def test_corrupt_metadata_is_ignored_and_unknown_higgsfield_model_is_classified(
    tmp_path,
) -> None:
    corrupt_job = tmp_path / "corrupt"
    corrupt_job.mkdir()
    (corrupt_job / "metadata.json").write_text("{", encoding="utf-8")

    failed_job = tmp_path / "unknown-model"
    failed_job.mkdir()
    (failed_job / "metadata.json").write_text(
        json.dumps(
            {
                "status": "failed",
                "failed_service": "higgsfield",
                "failure_code": "insufficient_credits",
                "updated_at": "invalid-timestamp",
                "request": {"video_model": "unknown-model"},
            }
        ),
        encoding="utf-8",
    )

    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "auth only"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "ok"),
    ):
        health = probe_external_health(jobs_dir=tmp_path)

    assert health.ready_for_submit is False
    assert health.services["higgsfield_auth"].reason == "insufficient_credits"


def test_naive_job_timestamp_is_interpreted_as_utc(tmp_path) -> None:
    metadata_path = tmp_path / "metadata.json"
    metadata_path.write_text("{}", encoding="utf-8")

    timestamp = _metadata_timestamp(
        {"updated_at": "2026-08-25T12:00:00"},
        metadata_path,
    )

    assert timestamp == datetime(2026, 8, 25, 12, tzinfo=timezone.utc).timestamp()


def _probe_with_elevenlabs_quota(quota):
    with patch(
        "jose_wipes.integrations.external_health.check_ffmpeg",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_openai",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_higgsfield",
        return_value=(True, "ok"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs",
        return_value=(True, "3 vozes disponiveis"),
    ), patch(
        "jose_wipes.integrations.external_health.check_elevenlabs_quota",
        return_value=quota,
    ):
        return probe_external_health()


def test_elevenlabs_without_balance_blocks_submission() -> None:
    health = _probe_with_elevenlabs_quota((99_500, 100_000, 1_800_000_000))

    elevenlabs = health.services["elevenlabs"]
    assert health.ready_for_submit is False
    assert elevenlabs.ok is False
    assert elevenlabs.reason == "insufficient_credits"
    assert "500 de 100.000 caracteres restantes" in elevenlabs.message


def test_elevenlabs_low_balance_warns_without_blocking() -> None:
    health = _probe_with_elevenlabs_quota((95_000, 100_000, None))

    elevenlabs = health.services["elevenlabs"]
    assert health.ready_for_submit is True
    assert elevenlabs.ok is True
    assert elevenlabs.reason == "low_balance"
    assert "Saldo baixo na ElevenLabs" in elevenlabs.message


def test_elevenlabs_unknown_balance_does_not_block() -> None:
    health = _probe_with_elevenlabs_quota(None)

    elevenlabs = health.services["elevenlabs"]
    assert health.ready_for_submit is True
    assert elevenlabs.ok is True
    assert elevenlabs.reason is None


def test_check_elevenlabs_quota_reads_subscription(monkeypatch) -> None:
    from jose_wipes.integrations import health_check

    subscription = SimpleNamespace(
        character_count=1_200,
        character_limit=30_000,
        next_character_count_reset_unix=1_800_000_000,
    )
    client = MagicMock()
    client.user.subscription.get.return_value = subscription
    monkeypatch.setattr(health_check, "ELEVENLABS_API_KEY", "sk_test")

    with patch("elevenlabs.client.ElevenLabs", return_value=client):
        assert health_check.check_elevenlabs_quota() == (1_200, 30_000, 1_800_000_000)


def test_check_elevenlabs_quota_returns_none_on_error(monkeypatch) -> None:
    from jose_wipes.integrations import health_check

    client = MagicMock()
    client.user.subscription.get.side_effect = RuntimeError("missing_permissions")
    monkeypatch.setattr(health_check, "ELEVENLABS_API_KEY", "sk_test")

    with patch("elevenlabs.client.ElevenLabs", return_value=client):
        assert health_check.check_elevenlabs_quota() is None
