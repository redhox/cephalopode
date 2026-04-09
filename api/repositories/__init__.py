import os

from repositories.bucket_repo import S3ContactRepository
from repositories.postgres_repo import PostgresRepository
from repositories.sqlite_repo import SqliteRepository

db_type = os.getenv("DATABASE_TYPE", "sqlite").lower()

if db_type == "postgres":
    pg_host = os.getenv("PGHOST", "localhost")
    pg_port = os.getenv("PGPORT", "5432")
    pg_db = os.getenv("PGDATABASE", "musique")
    pg_user = os.getenv("PGUSER", "postgres")
    pg_pass = os.getenv("PGPASSWORD", "postgres")
    dsn = (
        f"dbname={pg_db}"
        f" user={pg_user}"
        f" password={pg_pass}"
        f" host={pg_host}"
        f" port={pg_port}"
    )
    repo = PostgresRepository(dsn)
else:
    repo = SqliteRepository()

bucketS3 = S3ContactRepository(repo=repo)
