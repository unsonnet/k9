from typing import Iterable

from k9.providers.base import BaseProvider, GrantSpec, apimethod
from k9.providers.config import settings
from k9.providers.database import DatabaseProvider
from k9.providers.storage import HttpUrl, StorageProvider
from k9.types.base import Page
from k9.types.common import ResourceID
from k9.types.company import EmailStr, EmployeeDB, PhoneNumber
from pydantic import BaseModel

__all__ = [
    "Employee",
    "EmployeeProvider",
    "Page",
]


class Employee(BaseModel, frozen=True):
    id: ResourceID
    scope: ResourceID | None
    name: str
    title: str | None
    picture: HttpUrl
    email: EmailStr | None
    phone: PhoneNumber | None


class EmployeeProvider(BaseProvider):
    _mem: StorageProvider
    _db: DatabaseProvider

    def __init__(
        self,
        *,
        region: str | None = None,
        bucket: str | None = None,
        table: str | None = None,
    ) -> None:
        region = region or settings.aws_region
        # s3
        self._mem = StorageProvider(
            region=region,
            bucket=bucket or settings.s3_bucket,
        )
        # dynamodb
        self._db = DatabaseProvider(
            region=region,
            table=table or settings.dynamodb_table,
        )

    @property
    def permissions(self) -> Iterable[GrantSpec]:
        yield from self._mem.permissions
        yield from self._db.permissions

    # ──── Public Methods ────

    @apimethod
    def list_employees(
        self,
        *,
        id: ResourceID,
    ) -> Page[Employee]:
        items = self._db.list_items(f"companies/{id}/employees", EmployeeDB)
        return Page(
            items=[
                Employee(
                    id=item.id,
                    scope=item.scope,
                    name=item.name,
                    title=item.title,
                    picture=self._mem.sign(item.picture),
                    email=item.email,
                    phone=item.phone,
                )
                for item in items
            ],
            cursor=None,
        )
