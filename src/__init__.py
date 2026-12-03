"""API de gestión de partidos políticos - Litestar + arquitectura hexagonal."""

from __future__ import annotations

import os
import sys

# Algunas políticas de Windows bloquean las DLL de las extensiones C de
# SQLAlchemy. En Windows usamos el modo Python puro; en Linux (producción) se
# mantienen las extensiones C.
if sys.platform == "win32":
    os.environ.setdefault("DISABLE_SQLALCHEMY_CEXT", "1")

__version__ = "1.0.0"
