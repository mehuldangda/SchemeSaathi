"""HTTP REST client for communicating with the SchemeSaathi FastAPI backend."""

from __future__ import annotations

import os
from typing import Any, Optional

import httpx
import streamlit as st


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
    """Raised when the FastAPI backend is unreachable or returns an error status."""


class SchemeSaathiClient:
    """Thin REST client wrapping SchemeSaathi FastAPI endpoints."""

    def __init__(self, base_url: Optional[str] = None, timeout: float = 30.0) -> None:
        self.base_url = (base_url or resolve_backend_url()).rstrip("/")
        self.timeout = timeout

    def _request(self, method: str, path: str, **kwargs: Any) -> Any:
        url = f"{self.base_url}{path}"
        try:
            with httpx.Client(timeout=self.timeout) as client:
                response = client.request(method, url, **kwargs)
        except httpx.RequestError as exc:
            raise BackendAPIError(
                f"Unable to connect to the SchemeSaathi backend at {self.base_url}. "
                "Please ensure the FastAPI server is running."
            ) from exc

        if response.status_code >= 400:
            detail = response.text
            try:
                detail = response.json().get("detail", detail)
            except ValueError:
                pass
            raise BackendAPIError(f"Backend returned HTTP {response.status_code}: {detail}")

        return response.json()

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

    def search_documents(
        self,
        query: str,
        top_k: int = 5,
        scheme_id: Optional[str] = None,
        government_level: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"query": query, "top_k": top_k}
        if scheme_id:
            params["scheme_id"] = scheme_id
        if government_level:
            params["government_level"] = government_level
        return self._request("GET", "/retrieval/search", params=params)


@st.cache_resource
def get_api_client() -> SchemeSaathiClient:
    """Return cached FastAPI REST client."""
    return SchemeSaathiClient()
