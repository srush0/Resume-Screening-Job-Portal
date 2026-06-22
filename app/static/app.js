// ============= AUTHENTICATION & STORAGE =============

/**
 * Get JWT token from localStorage
 */
function getToken() {
    return localStorage.getItem('access_token');
}

/**
 * Get user from localStorage
 */
function getUser() {
    const userStr = localStorage.getItem('user');
    return userStr ? JSON.parse(userStr) : null;
}

/**
 * Store authentication tokens
 */
function storeTokens(accessToken, refreshToken, user) {
    localStorage.setItem('access_token', accessToken);
    localStorage.setItem('refresh_token', refreshToken);
    localStorage.setItem('user', JSON.stringify(user));
}

/**
 * Clear authentication
 */
function clearAuth() {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    localStorage.removeItem('user');
    sessionStorage.clear();
}

/**
 * Logout user
 */
function logout() {
    if (confirm('Are you sure you want to logout?')) {
        clearAuth();
        window.location.href = '/';
    }
}

// ============= NAVIGATION & UI =============

/**
 * Update navbar based on authentication status
 */
function updateNavbar() {
    const token = getToken();
    const user = getUser();
    const navAuth = document.getElementById('navAuth');
    const navDashboard = document.getElementById('navDashboard');
    const navSignup = document.getElementById('navSignup');
    const navLogout = document.getElementById('navLogout');
    
    if (!navAuth || !navDashboard || !navSignup || !navLogout) {
        return;
    }
    
    if (token && user) {
        // User is logged in
        navAuth.style.display = 'none';
        navSignup.style.display = 'none';
        navDashboard.style.display = 'block';
        navLogout.style.display = 'block';
    } else {
        // User is not logged in
        navAuth.style.display = 'block';
        navSignup.style.display = 'block';
        navDashboard.style.display = 'none';
        navLogout.style.display = 'none';
    }
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return getToken() !== null && getUser() !== null;
}

/**
 * Check if user is candidate
 */
function isCandidate() {
    const user = getUser();
    return user && user.role === 'candidate';
}

/**
 * Check if user is recruiter
 */
function isRecruiter() {
    const user = getUser();
    return user && user.role === 'recruiter';
}

/**
 * Redirect to login if not authenticated
 */
function requireAuth() {
    if (!isAuthenticated()) {
        window.location.href = '/login-page';
        return false;
    }
    return true;
}

/**
 * Redirect to login if not recruiter
 */
function requireRecruiter() {
    if (!isRecruiter()) {
        alert('This page is only for recruiters');
        window.location.href = '/';
        return false;
    }
    return true;
}

/**
 * Redirect to login if not candidate
 */
function requireCandidate() {
    if (!isCandidate()) {
        alert('This page is only for candidates');
        window.location.href = '/';
        return false;
    }
    return true;
}

// ============= API HELPERS =============

/**
 * Make authenticated API call
 */
async function apiCall(endpoint, options = {}) {
    const token = getToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    try {
        const response = await fetch(endpoint, {
            ...options,
            headers
        });
        
        if (response.status === 401) {
            clearAuth();
            window.location.href = '/login-page';
            return null;
        }
        
        const data = await response.json();
        return {
            ok: response.ok,
            status: response.status,
            data: data
        };
    } catch (error) {
        console.error('API Error:', error);
        return {
            ok: false,
            status: 0,
            error: error.message
        };
    }
}

// ============= FORM HELPERS =============

/**
 * Show error message in form
 */
function showError(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = message;
        element.classList.remove('d-none');
    }
}

/**
 * Hide error message
 */
function hideError(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.classList.add('d-none');
    }
}

/**
 * Clear all errors
 */
function clearErrors() {
    document.querySelectorAll('.text-danger').forEach(el => {
        if (!el.classList.contains('d-none')) {
            el.classList.add('d-none');
        }
    });
}

/**
 * Show success message
 */
function showSuccess(elementId, message) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = message;
        element.classList.remove('d-none');
    }
}

/**
 * Validate email
 */
function validateEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Validate password
 */
function validatePassword(password) {
    return password && password.length >= 6;
}

// ============= SKILL HANDLING =============

/**
 * Parse skills from comma-separated string
 */
function parseSkills(skillsString) {
    return skillsString
        .split(',')
        .map(s => s.trim())
        .filter(s => s.length > 0);
}

/**
 * Display skills as badges
 */
function displaySkillBadges(skills, container) {
    if (!container) return;
    
    container.innerHTML = '';
    skills.forEach(skill => {
        const badge = document.createElement('span');
        badge.className = 'badge bg-primary me-2 mb-2';
        badge.textContent = skill;
        container.appendChild(badge);
    });
}

// ============= SCORE FORMATTING =============

/**
 * Format score as percentage
 */
function formatScore(score) {
    return `${score.toFixed(1)}%`;
}

/**
 * Get score class (for styling)
 */
function getScoreClass(score) {
    if (score >= 80) return 'success';
    if (score >= 60) return 'info';
    if (score >= 40) return 'warning';
    return 'danger';
}

/**
 * Get score badge HTML
 */
function getScoreBadge(score) {
    const scoreClass = getScoreClass(score);
    return `<span class="badge bg-${scoreClass}">${formatScore(score)}</span>`;
}

// ============= NOTIFICATIONS =============

/**
 * Show toast notification
 */
function showNotification(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `alert alert-${type} alert-dismissible fade show`;
    toast.style.position = 'fixed';
    toast.style.top = '20px';
    toast.style.right = '20px';
    toast.style.zIndex = '9999';
    toast.style.minWidth = '300px';
    toast.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.remove();
    }, 5000);
}

// ============= LOADING STATES =============

/**
 * Show loading state on button
 */
function setButtonLoading(buttonId, isLoading) {
    const button = document.getElementById(buttonId);
    if (!button) return;
    
    if (isLoading) {
        button.disabled = true;
        button.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Loading...';
    } else {
        button.disabled = false;
        // Reset to original text (you may need to customize this)
    }
}

// ============= DATE FORMATTING =============

/**
 * Format date to readable string
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

/**
 * Format date with time
 */
function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// ============= PAGINATION =============

/**
 * Create pagination controls
 */
function createPagination(currentPage, totalPages, onPageChange) {
    let html = '<nav aria-label="Page navigation"><ul class="pagination">';
    
    // Previous button
    if (currentPage > 1) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="event.preventDefault(); ${onPageChange}(${currentPage - 1})">Previous</a></li>`;
    }
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        const active = i === currentPage ? 'active' : '';
        html += `<li class="page-item ${active}"><a class="page-link" href="#" onclick="event.preventDefault(); ${onPageChange}(${i})">${i}</a></li>`;
    }
    
    // Next button
    if (currentPage < totalPages) {
        html += `<li class="page-item"><a class="page-link" href="#" onclick="event.preventDefault(); ${onPageChange}(${currentPage + 1})">Next</a></li>`;
    }
    
    html += '</ul></nav>';
    return html;
}

// ============= INITIALIZATION =============

/**
 * Initialize app on page load
 */
function initApp() {
    updateNavbar();
    
    // Add event listeners for common elements
    const logoutBtn = document.querySelector('[onclick="logout()"]');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', (e) => {
            e.preventDefault();
            logout();
        });
    }
}

// ============= AUTO-RUN ON PAGE LOAD =============

// Run initialization when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initApp);
} else {
    initApp();
}

// ============= DEBUG HELPERS =============

/**
 * Log user info to console
 */
function logUserInfo() {
    console.log('User:', getUser());
    console.log('Token:', getToken());
    console.log('Is Authenticated:', isAuthenticated());
}

/**
 * Clear all storage (for testing)
 */
function clearAllStorage() {
    if (confirm('Clear all local storage? This cannot be undone.')) {
        localStorage.clear();
        sessionStorage.clear();
        window.location.href = '/';
    }
}
