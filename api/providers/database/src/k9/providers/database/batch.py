from collections.abc import Iterable
from contextlib import AbstractContextManager
from itertools import batched
from typing import Self

import boto3
from boto3.dynamodb.conditions import Key
from k9.providers.base import BaseProvider, ExceptionMap, GrantSpec, apimethod
from k9.providers.time import now
from k9.types.base import Partial, ResourceModel
from k9.types.errors import DomainInvariantViolation, DomainNotFound, DomainRateLimited
from types_boto3_dynamodb.service_resource import Table
from types_boto3_dynamodb.type_defs import TransactWriteItemTypeDef

from .types import DatabaseTypes

__all__ = [
    "DatabaseBatchProvider",
]


class DatabaseBatchProvider(AbstractContextManager, BaseProvider):
    _db: Table
    _txs: dict[str, TransactWriteItemTypeDef | None]

    def __init__(
        self,
        *,
        region: str,
        table: str,
    ) -> None:
        self._db = boto3.resource("dynamodb", region_name=region).Table(table)
        self._txs = {}

    @property
    def permissions(self) -> Iterable[GrantSpec]:
        yield GrantSpec(
            actions=(
                "dynamodb:BatchWriteItem",
                "dynamodb:ConditionCheckItem",
                "dynamodb:DeleteItem",
                "dynamodb:GetItem",
                "dynamodb:PutItem",
                "dynamodb:Query",
                "dynamodb:TransactWriteItems",
                "dynamodb:UpdateItem",
            ),
            resources=("dynamodb-table",),
        )

    @property
    def exception_map(self) -> ExceptionMap:
        dx = self._db.meta.client.exceptions
        return {
            DomainRateLimited: [
                dx.ProvisionedThroughputExceededException,
                dx.RequestLimitExceeded,
                dx.ThrottlingException,
            ],
            DomainNotFound: [
                dx.ConditionalCheckFailedException,
                dx.ResourceNotFoundException,
            ],
        }

    # ──── Public Methods ────

    @apimethod
    def __enter__(self) -> Self:
        self._txs.clear()
        return self

    @apimethod
    def __exit__(self, exc_type, exc_value, traceback) -> None:
        if exc_type is not None:
            return None
        self._txs.pop("", None)
        txs = [tx or self._exists(key) for key, tx in sorted(self._txs.items())]
        self._db.meta.client.transact_write_items(TransactItems=txs)
        return None

    @apimethod
    def check_item(self, key: str, /) -> None:
        if self._txs.get(key):
            raise DomainInvariantViolation
        self._txs[key] = self._exists(key)
        return None

    @apimethod
    def create_item(
        self,
        key: str,
        model: ResourceModel | None = None,
        /,
        **attrs: DatabaseTypes,
    ) -> None:
        if self._txs.get(key):
            raise DomainInvariantViolation
        attrs |= model.model_dump_dynamodb() if model else {}
        pk, sk = self._expand(key)
        self._txs[key] = {
            "Put": {
                "TableName": self._db.name,
                "Item": {
                    "pk": pk,
                    "sk": sk,
                    "$index": self._index(key),
                    "$created_at": now().isoformat(),
                    "$updated_at": None,
                }
                | attrs,
                "ConditionExpression": "attribute_not_exists(pk) AND attribute_not_exists(sk)",
            }
        }
        self._txs.setdefault(self._parent(key), None)
        return None

    @apimethod
    def read_item(self, key: str, /) -> dict[str, DatabaseTypes]:
        pk, sk = self._expand(key)
        resp = self._db.get_item(Key={"pk": pk, "sk": sk}, ConsistentRead=True)
        return resp.get("Item", {})

    @apimethod
    def list_items(
        self,
        key: str,
        /,
        exact: bool = False,
    ) -> Iterable[dict[str, DatabaseTypes]]:
        def filtered(r) -> Iterable[dict[str, DatabaseTypes]]:
            t = "/".join(key.split("/")[::2])
            return filter(lambda i: i["$index"]["type"] == t, r) if exact else r  # type: ignore

        pk, sk = self._expand(f"{key}/*")
        expr = Key("pk").eq(pk) & Key("sk").begins_with(sk.removesuffix("#*"))
        resp = self._db.query(KeyConditionExpression=expr, ConsistentRead=True)
        yield from filtered(resp["Items"])
        while cursor := resp.get("LastEvaluatedKey"):
            resp = self._db.query(
                KeyConditionExpression=expr,
                ConsistentRead=True,
                ExclusiveStartKey=cursor,
            )
            yield from filtered(resp["Items"])

    @apimethod
    def update_item(
        self,
        key: str,
        model: ResourceModel | Partial | None = None,
        /,
        **attrs: DatabaseTypes,
    ) -> None:
        if self._txs.get(key):
            raise DomainInvariantViolation
        attrs |= model.model_dump_dynamodb() if model else {}
        pk, sk = self._expand(key)
        attrs["updated_at"] = now().isoformat()
        names = {f"#n{i}": n for i, n in enumerate(attrs.keys())}
        values = {f":v{i}": v for i, v in enumerate(attrs.values())}
        updates = "SET " + ", ".join(f"{n} = {v}" for n, v in zip(names, values))
        self._txs[key] = {
            "Update": {
                "TableName": self._db.name,
                "Key": {"pk": pk, "sk": sk},
                "UpdateExpression": updates,
                "ExpressionAttributeNames": names,
                "ExpressionAttributeValues": values,
                "ConditionExpression": "attribute_exists(pk) AND attribute_exists(sk)",
            }
        }
        return None

    @apimethod
    def delete_item(self, key: str, /) -> None:
        for item in self.list_items(key):
            subkey = str(item["$index"]["key"])  # type: ignore
            if self._txs.get(subkey):
                raise DomainInvariantViolation
            self._txs[subkey] = {
                "Delete": {
                    "TableName": self._db.name,
                    "Key": {"pk": item["pk"], "sk": item["sk"]},
                }
            }
        return None

    # ──── Private Methods ────

    def _exists(self, key: str) -> TransactWriteItemTypeDef:
        pk, sk = self._expand(key)
        return {
            "ConditionCheck": {
                "TableName": self._db.name,
                "Key": {"pk": pk, "sk": sk},
                "ConditionExpression": (
                    "attribute_exists(pk) AND attribute_exists(sk)"
                ),
            }
        }

    @staticmethod
    def _expand(key: str) -> tuple[str, str]:
        path = [f"{t}#{i}" for t, i in batched(key.split("/"), 2)]
        return path[0], ";".join(path)

    @staticmethod
    def _index(key: str) -> dict[str, str]:
        path = key.split("/")
        return {"key": key, "type": "/".join(path[::2]), "id": "/".join(path[1::2])}

    @staticmethod
    def _parent(key: str) -> str:
        return "/".join(key.split("/")[:-2])
