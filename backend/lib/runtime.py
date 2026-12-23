import configparser
import os
from pathlib import Path
from typing import Literal

OperatingMode = Literal["demo", "live"]


class RuntimeConfigurationError(RuntimeError):
    pass


def _aws_credentials_configured() -> bool:
    if os.getenv("AWS_ACCESS_KEY_ID") and os.getenv("AWS_SECRET_ACCESS_KEY"):
        return True

    token_file = os.getenv("AWS_WEB_IDENTITY_TOKEN_FILE")
    if os.getenv("AWS_ROLE_ARN") and token_file and Path(token_file).is_file():
        return True

    if os.getenv("AWS_CONTAINER_CREDENTIALS_RELATIVE_URI") or os.getenv(
        "AWS_CONTAINER_CREDENTIALS_FULL_URI"
    ):
        return True

    profile = os.getenv("AWS_PROFILE") or os.getenv("AWS_DEFAULT_PROFILE") or "default"
    credentials_file = Path(
        os.getenv("AWS_SHARED_CREDENTIALS_FILE", str(Path.home() / ".aws" / "credentials"))
    )
    config_file = Path(
        os.getenv("AWS_CONFIG_FILE", str(Path.home() / ".aws" / "config"))
    )
    recognized_keys = {
        "aws_access_key_id",
        "credential_process",
        "role_arn",
        "sso_session",
        "sso_start_url",
    }

    for path in (credentials_file, config_file):
        if not path.is_file():
            continue
        parser = configparser.ConfigParser()
        parser.read(path)
        sections = {profile, f"profile {profile}"}
        for section in sections:
            if parser.has_section(section) and recognized_keys.intersection(parser[section]):
                return True
    return False


def get_operating_mode() -> OperatingMode:
    configured_mode = os.getenv("MONITORING_MODE")
    if configured_mode is None:
        raise RuntimeConfigurationError(
            "MONITORING_MODE must be explicitly set to 'demo' or 'live'."
        )
    mode = configured_mode.strip().lower()
    if mode == "demo":
        return "demo"
    if mode != "live":
        raise RuntimeConfigurationError(
            "MONITORING_MODE must be explicitly set to 'demo' or 'live'."
        )

    if os.getenv("AWS_LIVE_ENABLED", "false").strip().lower() != "true":
        raise RuntimeConfigurationError(
            "LIVE mode requires AWS_LIVE_ENABLED=true; no demo fallback was selected."
        )
    if not _aws_credentials_configured():
        raise RuntimeConfigurationError(
            "LIVE mode requires an AWS credential source (profile, credential pair, "
            "web identity, or container credentials). No AWS API calls were made."
        )
    return "live"
