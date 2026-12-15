from typing import TYPE_CHECKING, Self

from k9.types.base import Partial, ResourceModel
from k9.types.common import DateID, ResourceID, S3Url, SubresourceID, missing
from pydantic import HttpUrl

from .types import Address, Coordinates, EmailStr, Industry, PhoneNumber

__all__ = [
    "CompanyDB",
    "EmployeeDB",
    "LocationDB",
]


class EmployeeDB(ResourceModel, frozen=True):
    id: ResourceID
    date: DateID
    scope: ResourceID | None
    name: str
    title: str | None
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
            date: DateID | missing = ...,
            scope: ResourceID | None | missing = ...,
            name: str | missing = ...,
            title: str | None | missing = ...,
            picture: S3Url | missing = ...,
            email: EmailStr | None | missing = ...,
            phone: PhoneNumber | None | missing = ...,
        ) -> Partial[Self]: ...
    # END GENERATED PARTIAL SIGNATURE


class LocationDB(ResourceModel, frozen=True):
    id: SubresourceID
    scope: ResourceID | None
    address: Address
    geo: Coordinates

    # BEGIN GENERATED PARTIAL SIGNATURE
    if TYPE_CHECKING:

        @classmethod
        def partial(
            cls,
            *,
            id: SubresourceID | missing = ...,
            scope: ResourceID | None | missing = ...,
            address: Address | missing = ...,
            geo: Coordinates | missing = ...,
        ) -> Partial[Self]: ...
    # END GENERATED PARTIAL SIGNATURE


class CompanyDB(ResourceModel, frozen=True):
    id: ResourceID
    scope: ResourceID | None
    type: Industry
    name: str
    logo: S3Url
    website: HttpUrl | None

    # BEGIN GENERATED PARTIAL SIGNATURE
    if TYPE_CHECKING:

        @classmethod
        def partial(
            cls,
            *,
            id: ResourceID | missing = ...,
            scope: ResourceID | None | missing = ...,
            type: Industry | missing = ...,
            name: str | missing = ...,
            logo: S3Url | missing = ...,
            website: HttpUrl | None | missing = ...,
        ) -> Partial[Self]: ...
    # END GENERATED PARTIAL SIGNATURE
