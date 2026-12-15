from collections.abc import Iterable, Mapping
from urllib.parse import quote, unquote, urlsplit

import boto3
from botocore.config import Config
from k9.providers.base import BaseProvider, ExceptionMap, GrantSpec, apimethod
from k9.types.common import S3Url
from k9.types.errors import DomainForbidden, DomainNotFound
from types_boto3_s3.service_resource import Bucket

from .types import HttpUrl, StorageObject, UploadForm

__all__ = [
    "StorageProvider",
]


class StorageProvider(BaseProvider):
    _s3: Bucket

    def __init__(
        self,
        *,
        region: str,
        bucket: str,
    ) -> None:
        self._s3 = boto3.resource(
            "s3",
            region_name=region,
            endpoint_url=f"https://s3.{region}.amazonaws.com",
            config=Config(s3={"addressing_style": "virtual"}),
        ).Bucket(bucket)

    @property
    def permissions(self) -> Iterable[GrantSpec]:
        yield GrantSpec(
            actions=(
                "s3:GetObject",
                "s3:PutObject",
                "s3:DeleteObject",
            ),
            resources=("s3-bucket",),
        )

    @property
    def exception_map(self) -> ExceptionMap:
        sx = self._s3.meta.client.exceptions
        return {
            DomainForbidden: [
                sx.AccessDenied,
            ],
            DomainNotFound: [
                sx.NoSuchBucket,
                sx.NoSuchKey,
            ],
        }

    # ──── Public Methods ────

    @apimethod
    def presign_put(
        self,
        key: str,
        *,
        content_type: str,
        content_length: int,
        max_seconds: int,
        metadata: Mapping[str, str] = {},
    ) -> UploadForm:
        url = self._s3.meta.client.generate_presigned_url(
            ClientMethod="put_object",
            Params={
                "Bucket": self._s3.name,
                "Key": key,
                "ContentType": content_type,
                "ContentLength": content_length,
                "IfNoneMatch": "*",
                "Metadata": dict(metadata),
            },
            ExpiresIn=max_seconds,
            HttpMethod="PUT",
        )
        return UploadForm(
            url=HttpUrl(url),
            headers={
                "Content-Type": content_type,
                "Content-Length": str(content_length),
                "If-None-Match": "*",
                **{f"x-amz-meta-{k}": v for k, v in metadata.items()},
            },
        )

    @apimethod
    def url(self, key: str) -> S3Url:
        return S3Url(f"s3://{self._s3.name}/{quote(key, safe='/')}")

    @apimethod
    def sign(self, url: S3Url) -> HttpUrl:
        parts = urlsplit(url)
        bucket, key = parts.netloc, unquote(parts.path[1:])
        if bucket != self._s3.name:
            raise ValueError("S3 URL belongs to a different bucket")
        region = self._s3.meta.client.meta.region_name
        return HttpUrl(f"https://{bucket}.s3.{region}.amazonaws.com/{key}")

    @apimethod
    def read(self, key: str) -> StorageObject:
        return self._s3.Object(key).get()

    @apimethod
    def write(self, key: str, data: bytes, *, content_type: str) -> None:
        self._s3.put_object(Key=key, Body=data, ContentType=content_type)

    @apimethod
    def delete(self, key: str) -> None:
        self._s3.Object(key).delete()
