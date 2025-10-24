from .main import bp as main
from .auth import bp as auth
from .admin import bp as admin
from .parking import bp as parking

__all__ = ['main', 'auth', 'admin', 'parking']
