"""Currency rate service with remote refresh and local JSON cache fallback."""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime
from math import isfinite
from pathlib import Path
from typing import Any

import requests

from src.config import DATA_DIR


class CurrencyService:
    """Fetches currency rates for PEN and falls back to cached values."""

    API_URL = "https://open.er-api.com/v6/latest/PEN"
    EXPECTED_BASE = "PEN"
    SUPPORTED = ("USD", "PEN", "EUR", "GBP", "JPY", "BRL", "CLP", "BOB")
    FALLBACK_RATES = {
        "PEN": 1.0,
        "USD": 0.27,
        "EUR": 0.25,
        "GBP": 0.21,
        "JPY": 40.0,
        "BRL": 1.35,
        "CLP": 250.0,
        "BOB": 1.86,
    }

    def __init__(self, cache_path: Path | None = None, timeout: float = 6.0) -> None:
        """Initialize the service with a cache location and request timeout."""
        self.cache_path = cache_path or DATA_DIR / "rates_cache.json"
        self.timeout = timeout
        self.cache_path.parent.mkdir(parents=True, exist_ok=True)
        self.rates: dict[str, float] = self.FALLBACK_RATES.copy()
        self.updated_at = "Sin actualizar"
        self.source = "fallback interno"

    def load_rates(self) -> dict[str, float]:
        """Load rates from the API, cache, or bundled fallback values."""
        try:
            return self.refresh_rates()
        except requests.RequestException:
            cached = self._load_cache()
            if cached:
                self.rates = cached["rates"]
                self.updated_at = cached["updated_at"]
                self.source = "caché local"
                return self.rates
            self.updated_at = "Fallback sin conexión"
            self.source = "fallback interno"
            return self.rates

    def refresh_rates(self) -> dict[str, float]:
        """Fetch the latest exchange rates and persist them locally."""
        response = requests.get(
            self.API_URL,
            headers={"Accept": "application/json", "User-Agent": "DALIUnitConverter/1.0"},
            timeout=self.timeout,
        )
        response.raise_for_status()
        payload = response.json()
        if (
            payload.get("result") != "success"
            or payload.get("base_code") != self.EXPECTED_BASE
            or not isinstance(payload.get("rates"), dict)
        ):
            raise requests.RequestException("Respuesta inválida del servicio de monedas.")

        rates = self._filter_rates(payload["rates"])
        self.rates = rates
        self.updated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.source = "API remota"
        self._write_cache(rates, self.updated_at)
        return rates

    def _filter_rates(self, raw_rates: dict[str, Any]) -> dict[str, float]:
        """Return only the currencies supported by the application."""
        filtered: dict[str, float] = {}
        for code in self.SUPPORTED:
            value = raw_rates.get(code)
            if isinstance(value, bool) or not isinstance(value, int | float):
                continue
            numeric_value = float(value)
            if isfinite(numeric_value) and numeric_value > 0:
                filtered[code] = numeric_value
        if set(filtered) != set(self.SUPPORTED):
            raise requests.RequestException("La API no devolvió todas las monedas requeridas.")
        return filtered

    def _load_cache(self) -> dict[str, Any] | None:
        """Read cached rates when the remote service is unavailable."""
        if not self.cache_path.exists():
            return None
        try:
            payload = json.loads(self.cache_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            return None
        rates = payload.get("rates")
        base = payload.get("base")
        updated_at = payload.get("updated_at")
        if base != self.EXPECTED_BASE or not isinstance(rates, dict) or not isinstance(updated_at, str):
            return None
        try:
            filtered = self._filter_rates(rates)
        except requests.RequestException:
            return None
        return {"rates": filtered, "updated_at": updated_at}

    def _write_cache(self, rates: dict[str, float], updated_at: str) -> None:
        """Persist current rates so the app can work offline later."""
        payload = {"base": self.EXPECTED_BASE, "updated_at": updated_at, "rates": rates}
        self._write_json_atomic(payload)

    def _write_json_atomic(self, payload: dict[str, Any]) -> None:
        """Write JSON through a temporary file to avoid partial cache writes."""
        encoded = json.dumps(payload, ensure_ascii=False, indent=2)
        with tempfile.NamedTemporaryFile(
            "w",
            encoding="utf-8",
            dir=self.cache_path.parent,
            delete=False,
            prefix=f".{self.cache_path.name}.",
            suffix=".tmp",
        ) as tmp_file:
            tmp_file.write(encoded)
            tmp_path = Path(tmp_file.name)
        os.replace(tmp_path, self.cache_path)
