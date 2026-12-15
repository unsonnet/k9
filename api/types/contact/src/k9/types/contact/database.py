from typing import TYPE_CHECKING, Self

from k9.types.base import Partial, ResourceModel
from k9.types.common import DateID, ResourceID, S3Url, missing
from pydantic import EmailStr
from pydantic_extra_types.phone_numbers import PhoneNumber

__all__ = [
    "ContactDB",
    "EmailStr",
    "JobDB",
    "PhoneNumber",
]


class JobDB(ResourceModel, frozen=True):
    id: DateID
    scope: ResourceID | None
    company: ResourceID | None
    title: str | None
    email: EmailStr | None
    phone: PhoneNumber | None

    # BEGIN GENERATED PARTIAL SIGNATURE
    if TYPE_CHECKING:

        @classmethod
        def partial(
            cls,
            *,
            id: DateID | missing = ...,
            scope: ResourceID | None | missing = ...,
            company: ResourceID | None | missing = ...,
            title: str | None | missing = ...,
            email: EmailStr | None | missing = ...,
            phone: PhoneNumber | None | missing = ...,
        ) -> Partial[Self]: ...
    # END GENERATED PARTIAL SIGNATURE


class ContactDB(ResourceModel, frozen=True):
    id: ResourceID
    scope: ResourceID | None
    name: str
    picture: S3Url
    email: EmailStr | None
    phone: PhoneNumber | None

    # BEGIN GENERATED PARTIAL SIGNATURE
    if TYPE_CHECKING:

        @classmethod
        def partial(
            cls,
            *,
            id: ResourceID | missing = ...,
            scope: ResourceID | None | missing = ...,
            name: str | missing = ...,
            picture: S3Url | missing = ...,
            email: EmailStr | None | missing = ...,
            phone: PhoneNumber | None | missing = ...,
        ) -> Partial[Self]: ...
    # END GENERATED PARTIAL SIGNATURE
