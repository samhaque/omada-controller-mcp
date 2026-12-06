"""The generated SDK must stay importable (a name collision once broke omada_client.models).

Run: uv run pytest tests/test_sdk.py
"""

from __future__ import annotations

import importlib
import inspect
import pkgutil


def test_models_import() -> None:
    import omada_client.models as models

    assert models.ClientLockToAPSetting is not models.ClientLockToApSettingDup


def test_every_api_module_imports() -> None:
    import omada_client.api as api

    failed = []
    for mod in pkgutil.walk_packages(api.__path__, "omada_client.api."):
        try:
            importlib.import_module(mod.name)
        except Exception as exc:
            failed.append(f"{mod.name}: {type(exc).__name__}")
    assert not failed, failed[:5]


def test_readme_example_signature() -> None:
    from omada_client.api.ap import get_radios_config

    params = inspect.signature(get_radios_config.sync_detailed).parameters
    assert {"omadac_id", "site_id", "ap_mac", "client"} <= set(params)


def test_session_client_builds() -> None:
    # The generated client wraps httpx2, so a missing or renamed dependency shows up here.
    from omada_auth.auth import OmadaSession

    session = OmadaSession(
        base_url="https://controller.invalid:8043",
        client_id="id",
        client_secret="secret",
        verify_ssl=False,
    )
    session._token = "t"
    session._token_expires_at = float("inf")
    with session.client() as client:
        assert client.get_httpx_client().base_url.host == "controller.invalid"
