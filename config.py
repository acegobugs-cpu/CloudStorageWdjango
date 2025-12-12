import os

class Settings:
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:password@db:5432/mydb"
    )

    # LocalStack default
    S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://localstack:4566")
    S3_BUCKET = os.getenv("S3_BUCKET", "mybucket")
    AWS_ACCESS_KEY = os.getenv("AWS_ACCESS_KEY", "test")
    AWS_SECRET_KEY = os.getenv("AWS_SECRET_KEY", "test")
    AWS_REGION = os.getenv("AWS_REGION", "us-east-1")


settings = Settings()
