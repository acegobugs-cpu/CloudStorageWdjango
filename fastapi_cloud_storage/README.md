# FastAPI Cloud Storage System

A private cloud storage system built with FastAPI, PostgreSQL, SQLAlchemy, and S3/LocalStack. Features include file upload, secure downloads with presigned URLs, file sharing, and user authentication.

## Features

- **User Authentication**: JWT-based authentication with registration and login
- **File Upload**: Upload files with MIME type and size validation
- **Secure Downloads**: Presigned URLs for secure file access (1 hour expiration)
- **File Sharing**: Share files with other users by username
- **File Management**: List, view, and delete files
- **Access Control**: Only owners and shared users can access files

## Project Structure

```
fastapi_cloud_storage/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── README.md
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   ├── s3.py
│   ├── auth.py
│   ├── deps.py
│   └── routers/
│       ├── __init__.py
│       ├── users.py
│       └── files.py
└── frontend/
    ├── index.html
    ├── style.css
    ├── app.js
    └── README.md
```

## Prerequisites

- Docker and Docker Compose
- Python 3.13+ (for local development)

## Quick Start

### Using Docker Compose (Recommended)

1. **Clone or navigate to the project directory:**
   ```bash
   cd fastapi_cloud_storage
   ```

2. **Create a `.env` file** (optional, defaults are set in docker-compose.yml):
   ```bash
   cp .env.example .env
   # Edit .env with your configuration if needed
   ```

3. **Start all services:**
   ```bash
   docker-compose up --build
   ```

4. **Access the application:**
   - **Frontend Web App**: http://localhost:8000/app
   - **API Documentation**: http://localhost:8000/docs
   - **API Root**: http://localhost:8000
   - **Health Check**: http://localhost:8000/health

### Frontend Access

The frontend is included and can be accessed in two ways:

1. **Via FastAPI** (Recommended): http://localhost:8000/app
2. **Direct file access**: Open `frontend/index.html` in your browser (make sure the API is running on http://localhost:8000)

### Local Development

1. **Create a virtual environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   Create a `.env` file with:
   ```env
   DATABASE_URL=postgresql://postgres:password@localhost:5432/cloud_storage
   SECRET_KEY=your-secret-key-change-this-in-production
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=30
   S3_ENDPOINT_URL=http://localhost:4566
   S3_BUCKET_NAME=cloud-storage-bucket
   AWS_ACCESS_KEY_ID=test
   AWS_SECRET_ACCESS_KEY=test
   AWS_REGION=us-east-1
   APP_HOST=0.0.0.0
   APP_PORT=8000
   ```

4. **Start PostgreSQL and LocalStack:**
   ```bash
   docker-compose up db localstack
   ```

5. **Run the application:**
   ```bash
   uvicorn app.main:app --reload
   ```

## API Endpoints

### Authentication

- `POST /auth/register` - Register a new user
- `POST /auth/token` - Login and get JWT token

### Files

- `POST /files/upload` - Upload a file (requires authentication)
- `GET /files/` - List all accessible files (owned and shared)
- `GET /files/{file_id}/download` - Get presigned download URL
- `DELETE /files/{file_id}` - Delete a file (owner only)
- `POST /files/{file_id}/share` - Share a file with a user
- `DELETE /files/{file_id}/share` - Unshare a file from a user

## Usage Examples

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "securepassword123"
  }'
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/auth/token" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=john_doe&password=securepassword123"
```

### 3. Upload a File

```bash
curl -X POST "http://localhost:8000/files/upload" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "file=@/path/to/your/file.pdf"
```

### 4. List Files

```bash
curl -X GET "http://localhost:8000/files/" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Get Download URL

```bash
curl -X GET "http://localhost:8000/files/1/download" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Share a File

```bash
curl -X POST "http://localhost:8000/files/1/share" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"username": "jane_doe"}'
```

### 7. Delete a File

```bash
curl -X DELETE "http://localhost:8000/files/1" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## Configuration

### File Upload Limits

- **Max File Size**: 50MB (configurable in `app/config.py`)
- **Allowed MIME Types**: 
  - `image/jpeg`
  - `image/png`
  - `application/pdf`

### Presigned URLs

- **Default Expiration**: 1 hour (3600 seconds)
- Configurable in `app/config.py` via `PRESIGNED_URL_EXPIRATION`

### JWT Tokens

- **Default Expiration**: 30 minutes
- Configurable via `ACCESS_TOKEN_EXPIRE_MINUTES` in `.env`

## Database Schema

### Users Table
- `id`: Primary key
- `username`: Unique username
- `email`: Unique email
- `password_hash`: Bcrypt hashed password
- `created_at`: Timestamp

### Files Table
- `id`: Primary key
- `filename`: Original filename
- `filesize`: File size in bytes
- `filetype`: MIME type
- `s3_key`: S3 object key
- `owner_id`: Foreign key to users
- `uploaded_at`: Timestamp

### SharedFiles Table
- `id`: Primary key
- `file_id`: Foreign key to files
- `owner_id`: Foreign key to users (file owner)
- `shared_to_user_id`: Foreign key to users (recipient)
- `shared_at`: Timestamp

## Security Features

- **Password Hashing**: Bcrypt with automatic salt generation
- **JWT Authentication**: Secure token-based authentication
- **Presigned URLs**: Time-limited secure download links
- **Access Control**: File access restricted to owners and shared users
- **File Validation**: MIME type and size validation before upload

## Development

### Running Tests

```bash
# Add pytest and test files, then run:
pytest
```

### Database Migrations

The application uses SQLAlchemy's `create_all()` for table creation. For production, consider using Alembic for migrations:

```bash
pip install alembic
alembic init alembic
```

## Production Considerations

1. **Change SECRET_KEY**: Use a strong, randomly generated secret key
2. **Use Real S3**: Replace LocalStack with AWS S3 or compatible service
3. **Database**: Use managed PostgreSQL service
4. **CORS**: Configure proper CORS origins
5. **HTTPS**: Use HTTPS in production
6. **Rate Limiting**: Add rate limiting to prevent abuse
7. **Logging**: Configure proper logging and monitoring
8. **Backup**: Set up database and S3 backups

## Troubleshooting

### LocalStack S3 Issues

If LocalStack doesn't create the bucket automatically, you can create it manually:

```bash
aws --endpoint-url=http://localhost:4566 s3 mb s3://cloud-storage-bucket
```

### Database Connection Issues

Ensure PostgreSQL is running and accessible:
```bash
docker-compose ps
docker-compose logs db
```

### Port Conflicts

If ports 8000, 5432, or 4566 are already in use, modify `docker-compose.yml` to use different ports.

## License

This project is provided as-is for educational and development purposes.

