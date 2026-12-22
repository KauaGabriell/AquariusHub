import os
from urllib.parse import urlparse

test_database_url = os.environ.get("TEST_DATABASE_URL")
if test_database_url:
    parsed_url = urlparse(test_database_url)
    if (
        parsed_url.scheme != "postgresql+asyncpg"
        or not parsed_url.hostname
        or parsed_url.path != "/aquariushub_test"
        or parsed_url.query
        or parsed_url.fragment
    ):
        raise RuntimeError("TEST_DATABASE_URL deve apontar para aquariushub_test.")

# Never use local credentials in tests.
os.environ["FRONTEND_URL"] = "http://localhost:5173"
os.environ["DATABASE_URL"] = (
    test_database_url
    or "postgresql+asyncpg://test_user:test_password@localhost/test_db"
)
os.environ["JWT_SECRET"] = "test-only-jwt-secret-01234567890123456789"
os.environ["RESEND_KEY"] = "test-resend-key"
os.environ["FROM_EMAIL"] = "test@example.com"
os.environ["RESEND_INVITE_TEMPLATE_ID"] = "test-template-id"
