"""Punto de entrada para Uvicorn: `uvicorn src.main:app`."""

from src.app_factory import create_app

app = create_app()
