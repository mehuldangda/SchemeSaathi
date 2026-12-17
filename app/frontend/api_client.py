"""HTTP REST client for communicating with the SchemeSaathi FastAPI backend."""

from __future__ import annotations

import os
from typing import Any, Optional

import httpx
import streamlit as st

DEFAULT_TIMEOUT = httpx.Timeout(connect=5.0, read=35.0, write=10.0, pool=5.0)


def resolve_backend_url() -> str:
    """Resolve BACKEND_URL from env vars first, then Streamlit secrets, defaulting to local API."""
    env_url = (os.getenv("BACKEND_URL") or "").strip()
    if env_url:
        return env_url.rstrip("/")
    try:
        secret_url = str(st.secrets.get("BACKEND_URL", "")).strip()
        if secret_url:
            return secret_url.rstrip("/")
    except Exception:
        pass
    return "http://127.0.0.1:8000"


class BackendAPIError(RuntimeError):
    """Raised when the FastAPI backend is unreachable, times out, or returns an error status."""

    def __init__(self, message: str, error_kind: str = "http", status_code: Optional[int] = None) -> None:
        super().__init__(message)
        self.error_kind = error_kind
        self.status_code = status_code


class SchemeSaathiClient:
    """Thin REST client wrapping SchemeSaathi FastAPI endpoints."""

    def __init__(self, base_url: Optional[str] = None, timeout: httpx.Timeout | float = DEFAULT_TIMEOUT) -> None:
        self.base_url = (base_url or resolve_backend_url()).rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.request(method, url, **kwargs)
        except httpx.TimeoutException as exc:
            raise BackendAPIError(
                "Request to the SchemeSaathi backend timed out while waiting for the server response. "
                "Please try again or narrow your question to a single scheme.",
                error_kind="timeout",
            ) from exc
        except httpx.ConnectError as exc:
            raise BackendAPIError(
                f"Unable to connect to the SchemeSaathi backend at {self.base_url}. "
                "Please ensure the FastAPI server is running.",
                error_kind="connect",
            ) from exc
        except httpx.RequestError as exc:
            raise BackendAPIError(
                f"Network error while communicating with the SchemeSaathi backend ({type(exc).__name__}).",
                error_kind="network",
            ) from exc

        if response.status_code >= 400:
            detail = response.text
            try:
                detail = response.json().get("detail", detail)
            except ValueError:
                pass
            raise BackendAPIError(
                f"Backend returned HTTP {response.status_code}: {detail}",
                error_kind="http",
                status_code=response.status_code,
            )

        try:
            return response.json()
        except ValueError as exc:
            raise BackendAPIError(
                "Backend returned an invalid JSON payload.",
                error_kind="invalid_payload",
            ) from exc

    def health(self) -> dict[str, Any]:
        return self._request("GET", "/health")

    def list_schemes(
        self,
        government_level: Optional[str] = None,
        state: Optional[str] = None,
        category: Optional[str] = None,
        verification_status: Optional[str] = None,
        search: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        params = {
            k: v
            for k, v in {
                "government_level": government_level,
                "state": state,
                "category": category,
                "verification_status": verification_status,
                "search": search,
            }.items()
            if v
        }
        return self._request("GET", "/schemes", params=params)

    def get_scheme(self, scheme_id: str) -> dict[str, Any]:
        return self._request("GET", f"/schemes/{scheme_id}")

    def evaluate_eligibility(
        self,
        profile: dict[str, Any],
        government_level: Optional[str] = None,
        state_filter: Optional[str] = None,
        category_filter: Optional[str] = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {"profile": profile}
        if government_level:
            payload["government_level"] = government_level
        if state_filter:
            payload["state_filter"] = state_filter
        if category_filter:
            payload["category_filter"] = category_filter
        return self._request("POST", "/eligibility/evaluate", json=payload)

    def discover_schemes(
        self,
        profile: dict[str, Any],
        central_only: bool = False,
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            "/eligibility/discover",
            json={"profile": profile, "central_only": central_only},
        )

    def check_scheme_eligibility(
        self,
        scheme_id: str,
        profile: dict[str, Any],
    ) -> dict[str, Any]:
        return self._request(
            "POST",
            f"/eligibility/check/{scheme_id}",
            json={"profile": profile},
        )

    def compare_schemes(self, scheme_ids: list[str]) -> dict[str, Any]:
        return self._request("POST", "/schemes/compare", json={"scheme_ids": scheme_ids})

    def ask_assistant(
        self,
        question: str,
        scheme_id: Optional[str] = None,
        government_level: Optional[str] = None,
        top_k: int = 5,
        history: Optional[list[dict[str, str]]] = None,
    ) -> dict[str, Any]:
        payload: dict[str, Any] = {
            "question": question,
            "top_k": top_k,
            "history": history or [],
        }
        if scheme_id:
            payload["scheme_id"] = scheme_id
        if government_level:
            payload["government_level"] = government_level
        return self._request("POST", "/chat/ask", json=payload)


def get_api_client() -> SchemeSaathiClient:
    return SchemeSaathiClient()
