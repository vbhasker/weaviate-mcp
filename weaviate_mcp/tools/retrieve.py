import uuid as uuid_lib
from ..client import get_client
from ..schema import COLLECTIONS


def retrieve(doc_id: str, collection: str) -> dict:
    """
    Fetch a single document chunk by its UUID from the specified collection.

    Args:
        doc_id: The UUID string of the document chunk.
        collection: One of AccountNotes, ProductPromos, Contracts.

    Returns:
        Dict with all document properties, or an error message.
    """
    if collection not in COLLECTIONS:
        return {"error": f"Unknown collection '{collection}'. Choose from {COLLECTIONS}"}

    try:
        uid = uuid_lib.UUID(doc_id)
    except ValueError:
        return {"error": f"Invalid UUID: '{doc_id}'"}

    client = get_client()
    col = client.collections.get(collection)
    obj = col.query.fetch_object_by_id(uuid=uid)

    if obj is None:
        return {"error": f"Document '{doc_id}' not found in '{collection}'"}

    return {
        "id": str(obj.uuid),
        "collection": collection,
        **obj.properties,
    }
