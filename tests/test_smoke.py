import psycopg

from atlas.config import settings

def test_database_has_pgvector() -> None:
    with psycopg.connect(settings.database_url) as conn:
        conn.execute("create extension if not exists vector")
        row =  conn.execute(
            "select extname from pg_extension where extname = 'vector'"
        ).fetchone()
    assert row is not None