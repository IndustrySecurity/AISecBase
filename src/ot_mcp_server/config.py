from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    """Runtime settings loaded from environment variables."""

    ot_ti_api_base_url: str
    ot_ti_api_key: str
    request_timeout_ms: int = 5000

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            ot_ti_api_base_url=os.getenv("OT_TI_API_BASE_URL", "https://api.example.com/ot-ti"),
            ot_ti_api_key=os.getenv("OT_TI_API_KEY", ""),
            request_timeout_ms=int(os.getenv("REQUEST_TIMEOUT_MS", "5000")),
        )
