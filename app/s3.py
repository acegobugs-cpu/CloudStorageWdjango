"""
S3 client configuration and utility functions.
Handles S3 operations including bucket creation, file upload, and presigned URL generation.
"""
import boto3
from botocore.exceptions import ClientError
from app.config import settings
from botocore.config import Config
import logging

logger = logging.getLogger(__name__)

# Initialize S3 client
s3_client = boto3.client(
    "s3",
    endpoint_url=settings.S3_ENDPOINT_URL,
    aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
    aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
    region_name=settings.AWS_REGION,
    config=Config(s3={"addressing_style": "path"})
)


def ensure_bucket_exists():
    """
    Ensure the S3 bucket exists. Create it if it doesn't exist.
    This should be called at application startup.
    """
    try:
        # Check if bucket exists
        s3_client.head_bucket(Bucket=settings.S3_BUCKET_NAME)
        logger.info(f"Bucket '{settings.S3_BUCKET_NAME}' already exists")
    except ClientError as e:
        error_code = e.response.get("Error", {}).get("Code", "")
        if error_code == "404":
            # Bucket doesn't exist, create it
            try:
                if settings.S3_ENDPOINT_URL.startswith("http://localhost") or settings.S3_ENDPOINT_URL.startswith("http://localstack"):
                    # LocalStack doesn't require location constraint
                    s3_client.create_bucket(Bucket=settings.S3_BUCKET_NAME)
                else:
                    # AWS S3 requires location constraint
                    s3_client.create_bucket(
                        Bucket=settings.S3_BUCKET_NAME,
                        CreateBucketConfiguration={"LocationConstraint": settings.AWS_REGION}
                    )
                logger.info(f"Created bucket '{settings.S3_BUCKET_NAME}'")
            except ClientError as create_error:
                logger.error(f"Failed to create bucket: {create_error}")
                raise
        else:
            logger.error(f"Error checking bucket: {e}")
            raise


def upload_file_to_s3(file_content: bytes, s3_key: str, content_type: str) -> bool:
    """
    Upload a file to S3.
    
    Args:
        file_content: The file content as bytes
        s3_key: The S3 object key (path)
        content_type: The MIME type of the file
        
    Returns:
        True if upload successful, False otherwise
    """
    try:
        s3_client.put_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=s3_key,
            Body=file_content,
            ContentType=content_type
        )
        logger.info(f"Successfully uploaded file to S3: {s3_key}")
        return True
    except ClientError as e:
        logger.error(f"Failed to upload file to S3: {e}")
        return False


def delete_file_from_s3(s3_key: str) -> bool:
    """
    Delete a file from S3.
    
    Args:
        s3_key: The S3 object key (path)
        
    Returns:
        True if deletion successful, False otherwise
    """
    try:
        s3_client.delete_object(
            Bucket=settings.S3_BUCKET_NAME,
            Key=s3_key
        )
        logger.info(f"Successfully deleted file from S3: {s3_key}")
        return True
    except ClientError as e:
        logger.error(f"Failed to delete file from S3: {e}")
        return False


def generate_view_url(s3_key: str, expiration: int = None) -> str:
    if expiration is None:
        expiration = settings.PRESIGNED_URL_EXPIRATION

    url = s3_client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": settings.S3_BUCKET_NAME,
            "Key": s3_key,
        },
        ExpiresIn=expiration
    )

    if settings.S3_ENDPOINT_URL.startswith("http://localstack"):
        url = url.replace("http://localstack:4566", "http://localhost:4566")

    return url


def generate_download_url(s3_key: str, filename: str, expiration: int = None) -> str:
    if expiration is None:
        expiration = settings.PRESIGNED_URL_EXPIRATION

    url = s3_client.generate_presigned_url(
        "get_object",
        Params={
            "Bucket": settings.S3_BUCKET_NAME,
            "Key": s3_key,
            "ResponseContentDisposition": f'attachment; filename="{filename}"',
        },
        ExpiresIn=expiration
    )

    if settings.S3_ENDPOINT_URL.startswith("http://localstack"):
        url = url.replace("http://localstack:4566", "http://localhost:4566")

    return url


def list_bucket_objects():
    """
    List all objects in the S3 bucket (LocalStack) for debugging.
    """
    try:
        response = s3_client.list_objects_v2(Bucket=settings.S3_BUCKET_NAME)
        if "Contents" not in response:
            print("Bucket is empty")
            return []

        keys = [obj["Key"] for obj in response["Contents"]]
        print("Objects in bucket:")
        for k in keys:
            print(f" - {k}")
        return keys
    except Exception as e:
        print(f"Error listing bucket objects: {e}")
        return []
