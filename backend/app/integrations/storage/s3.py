"""S3-compatible object storage adapter for presigned media URLs."""

import boto3

from app.core.config import settings


class StorageClient:
    """Generates short-lived S3 presigned URLs for listing photos and FSSAI docs."""

    def __init__(self) -> None:
        self._s3 = boto3.client(
            "s3",
            aws_access_key_id=settings.AWS_ACCESS_KEY or None,
            aws_secret_access_key=settings.AWS_SECRET_KEY or None,
        )

    def create_presigned_upload(
        self, object_key: str, content_type: str = "image/webp", expires_in: int = 60
    ) -> str:
        """Issue a presigned PUT URL for direct client uploads."""
        return self._s3.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": settings.S3_BUCKET,
                "Key": object_key,
                "ContentType": content_type,
            },
            ExpiresIn=expires_in,
        )
