from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, EmailStr
from pydantic_extra_types.phone_numbers import PhoneNumber

__all__ = [
    "Address",
    "Coordinates",
    "EmailStr",
    "Industry",
    "PhoneNumber",
]


class Address(BaseModel, frozen=True):
    street: str
    city: str
    state: str
    zip: str


class Coordinates(BaseModel, frozen=True):
    lat: Decimal
    lng: Decimal


type Industry = Literal["insurance", "manufacturing", "retail"]
