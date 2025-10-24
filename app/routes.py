"""Compatibility shim for `app.routes`.

This project uses a `routes` package under `app/routes/` containing
blueprint modules (`main`, `auth`, `admin`, `parking`). A stray
`app/routes.py` file in the repo was shadowing that package which
caused imports like `from app.routes import main, auth, admin, parking`
to fail at runtime.

This module exposes the expected names by importing the blueprint
objects from the package modules. It is intentionally minimal and
safe to keep in place as long as the package modules exist.
"""
from importlib import import_module

def _load_bp(name):
    mod = import_module(f'app.routes.{name}')
    # modules use `bp = Blueprint(...)` so expose that
    return getattr(mod, 'bp')

main = _load_bp('main')
auth = _load_bp('auth')
admin = _load_bp('admin')
parking = _load_bp('parking')

__all__ = ['main', 'auth', 'admin', 'parking']