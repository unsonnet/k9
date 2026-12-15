from collections.abc import Iterable
from typing import overload

from k9.providers.base import BaseProvider, GrantSpec, apimethod
from k9.types.base import Partial, ResourceModel

from .batch import DatabaseBatchProvider
from .types import DatabaseTypes

__all__ = [
    "DatabaseProvider",
]


class DatabaseProvider(BaseProvider):
    _db: DatabaseBatchProvider

    def __init__(
        self,
        *,
        region: str,
        table: str,
    ) -> None:
        self._db = DatabaseBatchProvider(region=region, table=table)

    @property
    def permissions(self) -> Iterable[GrantSpec]:
        yield from self._db.permissions

    # ──── Public Methods ────

    @apimethod
    def batch(self) -> DatabaseBatchProvider:
        return self._db

    @apimethod
    def create_item(
        self,
        key: str,
        model: ResourceModel | None = None,
        /,
        **attrs: DatabaseTypes,
    ) -> None:
        with self.batch() as tx:
            tx.create_item(key, model, **attrs)
        return None

    @overload
    def read_item(self, key: str, /) -> dict[str, DatabaseTypes]: ...
    @overload
    def read_item[T: ResourceModel](self, key: str, model: type[T], /) -> T: ...
    @apimethod
    def read_item[T: ResourceModel](
        self, key: str, model: type[T] | None = None, /
    ) -> dict[str, DatabaseTypes] | T:
        raw = self._db.read_item(key)
        return model.model_validate(raw) if model else raw

    @overload
    def list_items(self, key: str, /) -> Iterable[dict[str, DatabaseTypes]]: ...
    @overload
    def list_items[T: ResourceModel](
        self, key: str, model: type[T], /
    ) -> Iterable[T]: ...
    @apimethod
    def list_items[T: ResourceModel](
        self, key: str, model: type[T] | None = None, /
    ) -> Iterable[dict[str, DatabaseTypes]] | Iterable[T]:
        raw = self._db.list_items(key, exact=True)
        return map(lambda i: model.model_validate(i), raw) if model else raw

    @apimethod
    def update_item(
        self,
        key: str,
        model: ResourceModel | Partial | None = None,
        /,
        **attrs: DatabaseTypes,
    ) -> None:
        with self.batch() as tx:
            tx.update_item(key, model, **attrs)
        return None

    @apimethod
    def delete_item(self, key: str, /) -> None:
        with self.batch() as tx:
            tx.delete_item(key)
        return None
