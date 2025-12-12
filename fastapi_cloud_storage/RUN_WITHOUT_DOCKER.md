# Running Without Docker

This guide shows how to run the Cloud Storage application without Docker.

## Prerequisites

1. **Python 3.13+** (you already have this)
2. **PostgreSQL** (or use SQLite for testing)
3. **LocalStack** (for S3) or use real AWS S3

## Step 1: Activate Virtual Environment

```bash
cd "/run/media/gm/New Volume/Project/Cloud_Storage"
source Cloud_Storage/bin/activate
```

## Step 2: Install Dependencies (if not already installed)

```bash
cd fastapi_cloud_storage
pip install -r requirements.txt
```

## Step 3: Set Up Database

### Option A: PostgreSQL (Recommended)

1. **Install PostgreSQL** (if not installed):
   ```bash
   # Ubuntu/Debian
   sudo apt-get install postgresql postgresql-contrib
   
   # Start PostgreSQL service
   sudo systemctl start postgresql
   ```

2. **Create database and user**:
   ```bash
   sudo -u postgres psql
   ```
   Then in PostgreSQL:
   ```sql
   CREATE DATABASE cloud_storage;
   CREATE USER postgres WITH PASSWORD 'password';
   GRANT ALL PRIVILEGES ON DATABASE cloud_storage TO postgres;
   \q
   ```

### Option B: Use SQLite (Easier for testing)

Modify `app/database.py` to use SQLite temporarily.

## Step 4: Set Up S3 Storage

### Option A: LocalStack (Recommended for local development)

1. **Install LocalStack**:
   ```bash
   pip install localstack
   ```

2. **Start LocalStack**:
   ```bash
   localstack start
   ```
   This will start LocalStack on `http://localhost:4566`

### Option B: Use Real AWS S3

Update your `.env` file with real AWS credentials.

## Step 5: Create .env File

Create a `.env` file in the `fastapi_cloud_storage` directory:

```bash
cd fastapi_cloud_storage
nano .env
```

Add the following content:

```env
# Database Configuration
DATABASE_URL=postgresql://postgres:password@localhost:5432/cloud_storage

# JWT Configuration
SECRET_KEY=your-secret-key-change-this-in-production-use-random-string
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# S3 / LocalStack Configuration
S3_ENDPOINT_URL=http://localhost:4566
S3_BUCKET_NAME=cloud-storage-bucket
AWS_ACCESS_KEY_ID=test
AWS_SECRET_ACCESS_KEY=test
AWS_REGION=us-east-1

# Application Configuration
APP_HOST=0.0.0.0
APP_PORT=8000
```

## Step 6: Run the Server

```bash
cd fastapi_cloud_storage
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The `--reload` flag enables auto-reload on code changes (useful for development).

## Step 7: Access the Application

- **Frontend**: http://localhost:8000/app
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## Quick Start Script

You can create a simple script to start everything:

```bash
#!/bin/bash
# start.sh

# Activate virtual environment
source ../Cloud_Storage/bin/activate

# Start LocalStack in background (if using)
# localstack start &

# Run the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

Make it executable:
```bash
chmod +x start.sh
./start.sh
```

## Troubleshooting

### Database Connection Error

- Make sure PostgreSQL is running: `sudo systemctl status postgresql`
- Check database credentials in `.env`
- Verify database exists: `psql -U postgres -l`

### S3/LocalStack Error

- Make sure LocalStack is running: `localstack status`
- Check LocalStack logs if bucket creation fails
- The app will still start even if S3 is not ready (it will log an error)

### Port Already in Use

- Change the port: `uvicorn app.main:app --port 8001`
- Or kill the process using port 8000:
  ```bash
  lsof -ti:8000 | xargs kill -9
  ```

### Module Not Found Errors

- Make sure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

## Alternative: Minimal Setup (SQLite + File Storage)

For quick testing without PostgreSQL and S3, you can modify the code to use:
- SQLite instead of PostgreSQL
- Local file storage instead of S3

But this requires code changes and is not recommended for production.

