from k9.resolvers.http.requests import Path
from k9.types.common import ResourceID
from pydantic import BaseModel

__all__ = [
    "List",
]


class List(BaseModel, frozen=True):
    id: Path[ResourceID]
