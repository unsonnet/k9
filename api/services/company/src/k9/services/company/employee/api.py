from k9.resolvers.http.errors import TooManyRequests, Unauthorized
from k9.resolvers.http.responses import OK
from k9.types.common import Caller
from k9.types.errors import (
    DomainRateLimited,
    DomainUnauthorized,
)

from .. import app
from .http import List
from .provider import Employee, EmployeeProvider, Page

provider = EmployeeProvider()
app.grant(*provider.permissions)


@app.get(
    "/companies/<id>/employees",
    summary="List company employees",
    tags=["company", "employee"],
    responses={
        200: "Company employees found",
        401: "Authentication required",
        429: "Too many requests",
    },
)
def list(
    caller: Caller,
    request: List,
) -> OK[Page[Employee]] | Unauthorized | TooManyRequests:
    try:
        caller.require_admin()
        page = provider.list_employees(
            id=request.id,
        )
        return OK(page)
    except DomainUnauthorized as exc:
        return Unauthorized(cause=exc)
    except DomainRateLimited as exc:
        return TooManyRequests(cause=exc)
