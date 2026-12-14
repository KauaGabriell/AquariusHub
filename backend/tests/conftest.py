import os

os.environ.setdefault("FRONTEND_URL", "http://localhost:5173")
os.environ.setdefault(
    "DATABASE_URL",
    "postgresql+asyncpg://test_user:test_password@localhost/test_db",
)
