from math import ceil
from typing import Any


def paginate(query, page: int = 1, limit: int = 20) -> dict[str, Any]:
    total = query.count()
    total_pages = ceil(total / limit) if total > 0 else 1
    offset = (page - 1) * limit
    items = query.offset(offset).limit(limit).all()
    return {
        "items": items,
        "total": total,
        "page": page,
        "limit": limit,
        "total_pages": total_pages,
    }
