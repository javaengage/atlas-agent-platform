from collections.abc import Iterator
from contextlib import contextmanager

import psycopg
from langchain.embeddings import init_embeddings
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.store.postgres import PostgresStore
from psycopg.rows import dict_row

from atlas.config import settings
from atlas.serde import CHECKPOINT_SERDE



@contextmanager
def persistence() -> Iterator[tuple[PostgresSaver, PostgresStore]]:
    index = {
        "dims": settings.embedding_dims,
        "embed": init_embeddings(settings.embedding_model),
        "fields": ["fact"],
    }

    with(
        psycopg.connect(settings.database_url, autocommit=True,
                        prepare_threshold=0, row_factory=dict_row) as conn,
        PostgresStore.from_conn_string(settings.database_url, index=index) as store,
    ):
        checkpointer = PostgresSaver(conn, serde=CHECKPOINT_SERDE)
        checkpointer.setup()
        store.setup()
        yield checkpointer, store
