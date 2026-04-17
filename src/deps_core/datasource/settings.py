from pydantic_settings import BaseSettings, SettingsConfigDict

from .constants import DBDialect, DBDriver


class SSLSettings(BaseSettings):
    key: str = ""
    cert: str = ""
    rootcert: str = ""
    mode: str = "verify-full"
    model_config = SettingsConfigDict(env_prefix="DATABASE_SSL")


class DatabaseSettings(BaseSettings):
    user: str
    password: str
    host: str
    port: str
    db: str
    ssl: SSLSettings = SSLSettings()
    dialect: DBDialect = DBDialect.POSTGRES
    driver: DBDriver = DBDriver.PSYCOPG2
    require_secure_transport: bool = False
    model_config = SettingsConfigDict(env_prefix="DATABASE_")
