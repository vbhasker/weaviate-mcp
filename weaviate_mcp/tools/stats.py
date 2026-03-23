from ..client import get_client
from ..schema import COLLECTIONS


def get_stats(collection: str = "all") -> dict:
    """
    Return object counts for one or all collections.

    Args:
        collection: Specific collection name, or 'all' for counts across all three.
                    Valid values: AccountNotes, ProductPromos, Contracts, all.

    Returns:
        Dict with collection name(s) and their object counts.
    """
    client = get_client()

    if collection == "all":
        counts = {}
        total = 0
        for name in COLLECTIONS:
            col = client.collections.get(name)
            agg = col.aggregate.over_all(total_count=True)
            count = agg.total_count or 0
            counts[name] = count
            total += count
        return {"collections": counts, "total": total}

    if collection not in COLLECTIONS:
        return {"error": f"Unknown collection '{collection}'. Choose from {COLLECTIONS} or 'all'"}

    col = client.collections.get(collection)
    agg = col.aggregate.over_all(total_count=True)
    return {"collection": collection, "count": agg.total_count or 0}
