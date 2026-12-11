"""Small helpers for optional local secrets."""

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError


def secret_section(name: str) -> dict:
    """Return one configured section, or an empty dict when secrets are absent."""
    try:
        return dict(st.secrets[name])
    except (StreamlitSecretNotFoundError, KeyError):
        return {}
