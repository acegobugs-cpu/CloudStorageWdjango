// API Configuration
const API_BASE_URL = 'http://localhost:8000';

// State Management
let currentUser = null;
let accessToken = null;
let files = [];

// DOM Elements
const authSection = document.getElementById('authSection');
const appSection = document.getElementById('appSection');
const navButtons = document.getElementById('navButtons');
const userInfo = document.getElementById('userInfo');
const usernameDisplay = document.getElementById('usernameDisplay');
const loginBtn = document.getElementById('loginBtn');
const registerBtn = document.getElementById('registerBtn');
const logoutBtn = document.getElementById('logoutBtn');
const loginForm = document.getElementById('loginForm');
const registerForm = document.getElementById('registerForm');
const loginFormElement = document.getElementById('loginFormElement');
const registerFormElement = document.getElementById('registerFormElement');
const showRegister = document.getElementById('showRegister');
const showLogin = document.getElementById('showLogin');
const uploadForm = document.getElementById('uploadForm');
const filesList = document.getElementById('filesList');
const refreshBtn = document.getElementById('refreshBtn');
const fileModal = document.getElementById('fileModal');
const modalTitle = document.getElementById('modalTitle');
const modalBody = document.getElementById('modalBody');
const closeModal = document.querySelector('.close');
const toast = document.getElementById('toast');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setupEventListeners();
});

// Event Listeners
function setupEventListeners() {
    // Auth navigation
    loginBtn.addEventListener('click', () => showAuthForm('login'));
    registerBtn.addEventListener('click', () => showAuthForm('register'));
    logoutBtn.addEventListener('click', handleLogout);
    showRegister.addEventListener('click', (e) => {
        e.preventDefault();
        showAuthForm('register');
    });
    showLogin.addEventListener('click', (e) => {
        e.preventDefault();
        showAuthForm('login');
    });

    // Forms
    loginFormElement.addEventListener('submit', handleLogin);
    registerFormElement.addEventListener('submit', handleRegister);
    uploadForm.addEventListener('submit', handleUpload);
    refreshBtn.addEventListener('click', loadFiles);

    // Modal
    closeModal.addEventListener('click', () => {
        fileModal.style.display = 'none';
    });
    window.addEventListener('click', (e) => {
        if (e.target === fileModal) {
            fileModal.style.display = 'none';
        }
    });
}

// Auth Functions
function checkAuth() {
    const token = localStorage.getItem('accessToken');
    const username = localStorage.getItem('username');
    
    if (token && username) {
        accessToken = token;
        currentUser = username;
        showApp();
    } else {
        showAuth();
    }
}

function showAuth() {
    authSection.style.display = 'flex';
    appSection.style.display = 'none';
    navButtons.style.display = 'flex';
    userInfo.style.display = 'none';
}

function showApp() {
    authSection.style.display = 'none';
    appSection.style.display = 'block';
    navButtons.style.display = 'none';
    userInfo.style.display = 'flex';
    usernameDisplay.textContent = currentUser;
    loadFiles();
}

function showAuthForm(form) {
    if (form === 'login') {
        loginForm.style.display = 'block';
        registerForm.style.display = 'none';
    } else {
        loginForm.style.display = 'none';
        registerForm.style.display = 'block';
    }
}

async function handleRegister(e) {
    e.preventDefault();
    
    const username = document.getElementById('registerUsername').value;
    const email = document.getElementById('registerEmail').value;
    const password = document.getElementById('registerPassword').value;

    try {
        const response = await fetch(`${API_BASE_URL}/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username, email, password }),
        });

        const data = await response.json();

        if (response.ok) {
            showToast('Registration successful! Please login.', 'success');
            showAuthForm('login');
            registerFormElement.reset();
        } else {
            showToast(data.detail || 'Registration failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Register error:', error);
    }
}

async function handleLogin(e) {
    e.preventDefault();
    
    const username = document.getElementById('loginUsername').value;
    const password = document.getElementById('loginPassword').value;

    try {
        const formData = new URLSearchParams();
        formData.append('username', username);
        formData.append('password', password);

        const response = await fetch(`${API_BASE_URL}/auth/token`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData,
        });

        const data = await response.json();

        if (response.ok) {
            accessToken = data.access_token;
            currentUser = username;
            localStorage.setItem('accessToken', accessToken);
            localStorage.setItem('username', username);
            showApp();
            showToast('Login successful!', 'success');
        } else {
            showToast(data.detail || 'Login failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Login error:', error);
    }
}

function handleLogout() {
    accessToken = null;
    currentUser = null;
    localStorage.removeItem('accessToken');
    localStorage.removeItem('username');
    files = [];
    showAuth();
    showToast('Logged out successfully', 'success');
}

// File Functions
async function handleUpload(e) {
    e.preventDefault();
    
    const fileInput = document.getElementById('fileInput');
    const file = fileInput.files[0];

    if (!file) {
        showToast('Please select a file', 'error');
        return;
    }

    // Validate file type
    const allowedTypes = ['image/jpeg', 'image/png', 'application/pdf'];
    if (!allowedTypes.includes(file.type)) {
        showToast('Invalid file type. Allowed: JPEG, PNG, PDF', 'error');
        return;
    }

    // Validate file size (50MB)
    const maxSize = 50 * 1024 * 1024;
    if (file.size > maxSize) {
        showToast('File size exceeds 50MB limit', 'error');
        return;
    }

    try {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/files/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
            },
            body: formData,
        });

        const data = await response.json();

        if (response.ok) {
            showToast('File uploaded successfully!', 'success');
            uploadForm.reset();
            loadFiles();
        } else {
            showToast(data.detail || 'Upload failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Upload error:', error);
    }
}

async function loadFiles() {
    try {
        filesList.innerHTML = '<p class="loading">Loading files...</p>';

        const response = await fetch(`${API_BASE_URL}/files/`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
            },
        });

        const data = await response.json();

        if (response.ok) {
            files = data;
            renderFiles();
        } else {
            if (response.status === 401) {
                handleLogout();
                showToast('Session expired. Please login again.', 'error');
            } else {
                showToast(data.detail || 'Failed to load files', 'error');
                filesList.innerHTML = '<p class="empty">Failed to load files</p>';
            }
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Load files error:', error);
        filesList.innerHTML = '<p class="empty">Network error</p>';
    }
}

function renderFiles() {
    if (files.length === 0) {
        filesList.innerHTML = '<p class="empty">No files yet. Upload your first file!</p>';
        return;
    }

    filesList.innerHTML = files.map(file => `
        <div class="file-card">
            <div class="file-info-card">
                <div class="file-name">${escapeHtml(file.filename)}</div>
                <div class="file-meta">
                    <span>${formatFileSize(file.filesize)}</span>
                    <span>${file.filetype}</span>
                    <span>${formatDate(file.uploaded_at)}</span>
                </div>
                <div class="file-badges">
                    ${file.is_shared 
                        ? '<span class="badge badge-shared">Shared with me</span>' 
                        : '<span class="badge badge-owned">Owned</span>'}
                </div>
            </div>
            <div class="file-actions">
                <button class="btn btn-success btn-small" onclick="downloadFile(${file.id}, '${escapeHtml(file.filename)}')">
                    Download
                </button>
                ${!file.is_shared ? `
                    <button class="btn btn-primary btn-small" onclick="showShareModal(${file.id})">
                        Share
                    </button>
                    <button class="btn btn-danger btn-small" onclick="deleteFile(${file.id})">
                        Delete
                    </button>
                ` : ''}
            </div>
        </div>
    `).join('');
}

async function downloadFile(fileId, filename) {
    try {
        const response = await fetch(`${API_BASE_URL}/files/${fileId}/download`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
            },
        });

        const data = await response.json();

        if (response.ok) {
            // Open download URL in new tab
            window.open(data.download_url, '_blank');
            showToast('Download started', 'success');
        } else {
            showToast(data.detail || 'Download failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Download error:', error);
    }
}

function showShareModal(fileId) {
    modalTitle.textContent = 'Share File';
    modalBody.innerHTML = `
        <form id="shareForm">
            <div class="modal-form-group">
                <label for="shareUsername">Username to share with:</label>
                <input type="text" id="shareUsername" required minlength="3" maxlength="50">
            </div>
            <div class="modal-actions">
                <button type="button" class="btn btn-secondary" onclick="fileModal.style.display='none'">Cancel</button>
                <button type="submit" class="btn btn-primary">Share</button>
            </div>
        </form>
    `;
    
    fileModal.style.display = 'block';
    
    document.getElementById('shareForm').addEventListener('submit', async (e) => {
        e.preventDefault();
        const username = document.getElementById('shareUsername').value;
        await shareFile(fileId, username);
    });
}

async function shareFile(fileId, username) {
    try {
        const response = await fetch(`${API_BASE_URL}/files/${fileId}/share`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ username }),
        });

        const data = await response.json();

        if (response.ok) {
            showToast(`File shared with ${username}`, 'success');
            fileModal.style.display = 'none';
            loadFiles();
        } else {
            showToast(data.detail || 'Share failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Share error:', error);
    }
}

async function deleteFile(fileId) {
    if (!confirm('Are you sure you want to delete this file? This action cannot be undone.')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE_URL}/files/${fileId}`, {
            method: 'DELETE',
            headers: {
                'Authorization': `Bearer ${accessToken}`,
            },
        });

        if (response.ok || response.status === 204) {
            showToast('File deleted successfully', 'success');
            loadFiles();
        } else {
            const data = await response.json();
            showToast(data.detail || 'Delete failed', 'error');
        }
    } catch (error) {
        showToast('Network error. Please try again.', 'error');
        console.error('Delete error:', error);
    }
}

// Utility Functions
function showToast(message, type = 'success') {
    toast.textContent = message;
    toast.className = `toast ${type} show`;
    
    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString() + ' ' + date.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Make functions available globally for onclick handlers
window.downloadFile = downloadFile;
window.showShareModal = showShareModal;
window.deleteFile = deleteFile;

