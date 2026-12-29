import tempfile

from app.core.config import settings

settings.database_dir = tempfile.mkdtemp()
settings.serper_api_key = "test"
settings.visitor_minute_limit = 1000

from app.core.database import init_database

init_database()
