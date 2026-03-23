from weaviate.classes.query import Filter, MetadataQuery
from ..client import get_client
from ..schema import COLLECTIONS


def search(
    query: str,
    collection: str,
    limit: int = 5,
    alpha: float = 0.5,
    account_id: str | None = None,
    salesforce_account_id: str | None = None,
) -> dict:
    """
    Hybrid search over a Weaviate collection using vector + keyword (BM25).

    Each result is complete and self-contained — it includes the full document chunk
    content plus all metadata. No follow-up retrieval call is needed.

    Args:
        query: The search query text.
        collection: One of AccountNotes, ProductPromos, Contracts.
        limit: Maximum number of results to return.
        alpha: Blend between vector (1.0) and keyword/BM25 (0.0). Default 0.5.
        account_id: Optional internal account ID to filter results.
        salesforce_account_id: Optional Salesforce account ID to filter results.

    Returns:
        Dict with 'query', 'collection', 'count', and 'results' list. Each result
        contains: rank (1=best), id, collection, title, source, content (full chunk),
        chunk_index, total_chunks, chunk_position (0.0–1.0 location in doc), score
        (hybrid relevance), account_id, salesforce_account_id.
    """
    if collection not in COLLECTIONS:
        return {"error": f"Unknown collection '{collection}'. Choose from {COLLECTIONS}"}

    client = get_client()
    col = client.collections.get(collection)

    filters = []
    if account_id:
        filters.append(Filter.by_property("account_id").equal(account_id))
    if salesforce_account_id:
        filters.append(Filter.by_property("salesforce_account_id").equal(salesforce_account_id))

    combined_filter = None
    if len(filters) == 2:
        combined_filter = Filter.all_of(filters)
    elif len(filters) == 1:
        combined_filter = filters[0]

    response = col.query.hybrid(
        query=query,
        alpha=alpha,
        limit=limit,
        return_metadata=MetadataQuery(score=True),
        filters=combined_filter,
    )

    results = []
    for rank, obj in enumerate(response.objects, start=1):
        chunk_index = obj.properties.get("chunk_index")
        total_chunks = obj.properties.get("total_chunks")
        chunk_position = round(chunk_index / total_chunks, 3) if total_chunks else None
        results.append({
            "rank": rank,
            "id": str(obj.uuid),
            "collection": collection,
            "title": obj.properties.get("title"),
            "source": obj.properties.get("source"),
            "content": obj.properties.get("content"),
            "chunk_index": chunk_index,
            "total_chunks": total_chunks,
            "chunk_position": chunk_position,
            "score": obj.metadata.score if obj.metadata else None,
            "account_id": obj.properties.get("account_id"),
            "salesforce_account_id": obj.properties.get("salesforce_account_id"),
        })

    return {"query": query, "collection": collection, "count": len(results), "results": results}
