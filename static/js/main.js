// Faculty Feedback Collection System (FFCS) General JS Utilities

// Helper to create and return toast container if it doesn't exist
function createToastContainer() {
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container-custom';
        document.body.appendChild(container);
    }
    return container;
}

/**
 * Display a premium glassmorphic toast notification.
 * @param {string} message - Notification text
 * @param {string} type - 'success' or 'error'
 */
function showToast(message, type = 'success') {
    const container = createToastContainer();
    const toast = document.createElement('div');
    toast.className = `toast show glass-toast ${type} align-items-center border-0 m-2 animate-fade-in`;
    toast.setAttribute('role', 'alert');
    toast.setAttribute('aria-live', 'assertive');
    toast.setAttribute('aria-atomic', 'true');
    
    const iconClass = type === 'success' ? 'fa-check-circle text-success' : 'fa-exclamation-circle text-danger';
    
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                <i class="fas ${iconClass} me-2"></i>
                <span>${message}</span>
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Close" onclick="this.parentElement.parentElement.remove()"></button>
        </div>
    `;
    
    container.appendChild(toast);
    
    // Auto-remove toast after 4.5 seconds
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateY(-10px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4500);
}

/**
 * Wrapper for API Fetch requests returning JSON.
 * @param {string} url - API Endpoint URL
 * @param {string} method - HTTP Verb (GET, POST, DELETE, etc.)
 * @param {object} data - Object to stringify to body (for POST/PUT)
 */
async function apiRequest(url, method = 'GET', data = null) {
    const headers = {
        'Content-Type': 'application/json'
    };
    
    const config = {
        method,
        headers
    };
    
    if (data && (method === 'POST' || method === 'PUT')) {
        config.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(url, config);
        const result = await response.json();
        return {
            status: response.status,
            success: response.ok && result.success,
            data: result,
            message: result.message || 'Request executed.'
        };
    } catch (error) {
        console.error('API Request Failure:', error);
        return {
            status: 500,
            success: false,
            data: null,
            message: 'Network error. Check connection and try again.'
        };
    }
}

/**
 * Handle user logout across pages.
 */
async function handleLogout() {
    const result = await apiRequest('/logout', 'POST');
    if (result.success) {
        window.location.href = '/login';
    } else {
        showToast(result.message, 'error');
    }
}

// Highlight the active link in the glass navbar
document.addEventListener('DOMContentLoaded', () => {
    const currentPath = window.location.pathname;
    const navLinks = document.querySelectorAll('.nav-link');
    
    navLinks.forEach(link => {
        const href = link.getAttribute('href');
        if (href && currentPath === href) {
            link.classList.add('active');
        }
    });
});
