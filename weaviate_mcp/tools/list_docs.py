from weaviate.classes.query import Filter
from ..client import get_client
from ..schema import COLLECTIONS


def list_documents(
    collection: str,
    limit: int = 20,
    offset: int = 0,
    account_id: str | None = None,
    salesforce_account_id: str | None = None,
) -> dict:
    """
    List document chunks in a collection with optional pagination and account filtering.

    Args:
        collection: One of AccountNotes, ProductPromos, Contracts.
        limit: Number of results per page (max 100).
        offset: Number of results to skip for pagination.
        account_id: Optional internal account ID to filter results.
        salesforce_account_id: Optional Salesforce account ID to filter results.

    Returns:
        Dict with 'documents' list, 'count', 'offset', and 'collection'.
    """
    if collection not in COLLECTIONS:
        return {"error": f"Unknown collection '{collection}'. Choose from {COLLECTIONS}"}

    limit = min(limit, 100)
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

    response = col.query.fetch_objects(
        limit=limit,
        offset=offset,
        filters=combined_filter,
    )

    documents = [
        {"id": str(obj.uuid), **obj.properties}
        for obj in response.objects
    ]

    return {
        "collection": collection,
        "documents": documents,
        "count": len(documents),
        "offset": offset,
    }
