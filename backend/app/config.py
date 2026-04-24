from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    mysql_host: str = "db"
    mysql_port: int = 3306
    mysql_user: str = "animeapp"
    mysql_password: str = "animeapp"
    mysql_database: str = "anime_db"

    jwt_secret: str = "change-me"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    admin_bootstrap_username: str = "admin"
    admin_bootstrap_password: str = "Admin123!"

    model_config = SettingsConfigDict(env_file=".env", case_sensitive=False)


settings = Settings()
