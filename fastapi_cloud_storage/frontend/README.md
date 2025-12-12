# Cloud Storage Frontend

A simple, modern web interface for the Cloud Storage API.

## Features

- **User Authentication**: Login and registration forms
- **File Upload**: Drag-and-drop file upload with validation
- **File Management**: View, download, share, and delete files
- **File Sharing**: Share files with other users by username
- **Responsive Design**: Works on desktop and mobile devices
- **Real-time Updates**: Automatic file list refresh

## Usage

### Option 1: Open Directly in Browser

1. Make sure the FastAPI backend is running on `http://localhost:8000`
2. Open `index.html` in your web browser
3. The frontend will connect to the API automatically

### Option 2: Serve via FastAPI

The backend is configured to serve the frontend. Access it at:
- http://localhost:8000/app

### Option 3: Use a Simple HTTP Server

```bash
cd frontend
python -m http.server 8080
```

Then open http://localhost:8080 in your browser.

## Configuration

If your API is running on a different URL, edit `app.js` and change:

```javascript
const API_BASE_URL = 'http://localhost:8000';
```

## Features Overview

### Authentication
- **Register**: Create a new account with username, email, and password
- **Login**: Authenticate with username and password
- **Logout**: Clear session and return to login

### File Operations
- **Upload**: Select and upload files (JPEG, PNG, PDF, max 50MB)
- **List**: View all files you own or that are shared with you
- **Download**: Get presigned URLs for secure file downloads
- **Share**: Share files with other users by username
- **Delete**: Remove files (owner only)

### UI Features
- Clean, modern interface
- Toast notifications for user feedback
- Modal dialogs for file actions
- Responsive design for mobile devices
- File type and size validation
- Loading states and error handling

## Browser Compatibility

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)
- Mobile browsers

## File Structure

```
frontend/
├── index.html    # Main HTML structure
├── style.css     # Styling and layout
├── app.js        # Application logic and API integration
└── README.md     # This file
```

## API Integration

The frontend communicates with the FastAPI backend using:
- REST API endpoints
- JWT authentication
- Form data for file uploads
- JSON for other requests

All API calls include the JWT token in the Authorization header for authenticated requests.

