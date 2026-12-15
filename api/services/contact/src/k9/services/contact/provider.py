from functools import cached_property
from typing import Iterable

from k9.providers.base import BaseProvider, GrantSpec, apimethod
from k9.providers.config import settings
from k9.providers.database import DatabaseProvider
from k9.providers.storage import HttpUrl, StorageProvider, UploadForm
from k9.resolvers.http.requests import ImageFormat
from k9.types.common import ResourceID, S3Url, missing
from k9.types.contact import ContactDB, EmailStr, PhoneNumber
from pydantic import BaseModel

__all__ = [
    "Contact",
    "ContactProvider",
    "UploadForm",
]


class Contact(BaseModel, frozen=True):
    id: ResourceID
    scope: ResourceID | None
    name: str
    picture: HttpUrl
    email: EmailStr | None
    phone: PhoneNumber | None


class ContactProvider(BaseProvider):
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
    def create_contact(
        self,
        *,
        id: ResourceID,
        scope: ResourceID | None,
        name: str,
        email: EmailStr | None,
        phone: PhoneNumber | None,
    ) -> Contact:
        self._db.create_item(
            f"contacts/{id}",
            ContactDB(
                id=id,
                scope=scope,
                name=name,
                picture=self.default_picture,
                email=email,
                phone=phone,
            ),
        )
        return self.read_contact(id=id)

    @apimethod
    def read_contact(
        self,
        *,
        id: ResourceID,
    ) -> Contact:
        item = self._db.read_item(f"contacts/{id}", ContactDB)
        return Contact(
            id=item.id,
            scope=item.scope,
            name=item.name,
            picture=self._mem.sign(item.picture),
            email=item.email,
            phone=item.phone,
        )

    @apimethod
    def update_contact(
        self,
        *,
        id: ResourceID,
        scope: ResourceID | None | missing,
        name: str | missing,
        picture: None | missing,
        email: EmailStr | None | missing,
        phone: PhoneNumber | None | missing,
    ) -> Contact:
        self._db.update_item(
            f"contacts/{id}",
            ContactDB.partial(
                scope=scope,
                name=name,
                picture=self.default_picture if picture is None else missing,
                email=email,
                phone=phone,
            ),
        )
        return self.read_contact(id=id)

    @apimethod
    def delete_contact(
        self,
        *,
        id: ResourceID,
    ) -> None:
        return self._db.delete_item(f"contacts/{id}")

    @apimethod
    def upload_picture(
        self,
        *,
        id: ResourceID,
        format: ImageFormat,
        length: int,
    ) -> UploadForm:
        return self._mem.presign_put(
            f"uploads/contacts/{id}/picture.{format}",
            content_type=format.content_type,
            content_length=length,
            max_seconds=5 * 60,
        )

    # ──── Private Methods ────

    @cached_property
    def default_picture(self) -> S3Url:
        return self._mem.url("contacts/default/picture.jxl")
