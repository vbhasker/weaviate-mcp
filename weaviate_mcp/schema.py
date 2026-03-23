from weaviate.classes.config import Configure, Property, DataType
from .client import get_client

COLLECTIONS = ["AccountNotes", "ProductPromos", "Contracts"]


def ensure_all_schemas() -> None:
    client = get_client()
    for name in COLLECTIONS:
        if not client.collections.exists(name):
            client.collections.create(
                name=name,
                vectorizer_config=Configure.Vectorizer.text2vec_openai(
                    model="text-embedding-3-small"
                ),
                properties=[
                    Property(name="title",        data_type=DataType.TEXT),
                    Property(name="content",      data_type=DataType.TEXT),
                    Property(name="source",       data_type=DataType.TEXT),
                    Property(name="chunk_index",  data_type=DataType.INT),
                    Property(name="total_chunks", data_type=DataType.INT),
                    Property(
                        name="account_id",
                        data_type=DataType.TEXT,
                        skip_vectorization=True,
                    ),
                    Property(
                        name="salesforce_account_id",
                        data_type=DataType.TEXT,
                        skip_vectorization=True,
                    ),
                ],
            )
