// Security configuration for the frontend

// API Base URL - should come from environment variable in production
export const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

// Token storage keys
const ACCESS_TOKEN_KEY = 'access_token';
const TOKEN_TYPE_KEY = 'token_type';

/**
 * Store authentication token securely
 * @param {string} token - Access token
 * @param {string} tokenType - Token type (usually "bearer")
 */
export function storeAuthToken(token, tokenType = 'bearer') {
    if (!token) {
        console.error('Attempted to store null/undefined token');
        return;
    }
    
    // Store in sessionStorage (safer than localStorage for sensitive data)
    // Note: For production, consider using memory-only storage with proper refresh mechanism
    sessionStorage.setItem(ACCESS_TOKEN_KEY, token);
    sessionStorage.setItem(TOKEN_TYPE_KEY, tokenType);
}

/**
 * Retrieve stored authentication token
 * @returns {string|null} Access token or null if not found
 */
export function getAuthToken() {
    return sessionStorage.getItem(ACCESS_TOKEN_KEY);
}

/**
 * Retrieve token type
 * @returns {string} Token type (default: "bearer")
 */
export function getTokenType() {
    return sessionStorage.getItem(TOKEN_TYPE_KEY) || 'bearer';
}

/**
 * Clear authentication token
 */
export function clearAuthToken() {
    sessionStorage.removeItem(ACCESS_TOKEN_KEY);
    sessionStorage.removeItem(TOKEN_TYPE_KEY);
}

/**
 * Check if user is authenticated
 * @returns {boolean} True if authenticated
 */
export function isAuthenticated() {
    return !!getAuthToken();
}

/**
 * Get authorization header for API requests
 * @returns {Object} Authorization header object
 */
export function getAuthHeader() {
    const token = getAuthToken();
    const tokenType = getTokenType();
    
    if (!token) {
        return {};
    }
    
    return {
        'Authorization': `${tokenType} ${token}`
    };
}

/**
 * Sanitize user input to prevent XSS
 * @param {string} input - User input
 * @returns {string} Sanitized input
 */
export function sanitizeInput(input) {
    if (typeof input !== 'string') {
        return input;
    }
    
    // Create a temporary element to leverage browser's HTML encoding
    const temp = document.createElement('div');
    temp.textContent = input;
    return temp.innerHTML;
}

/**
 * Validate email format
 * @param {string} email - Email address
 * @returns {boolean} True if valid email
 */
export function validateEmail(email) {
    const emailRegex = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    return emailRegex.test(email);
}

/**
 * Validate password strength
 * @param {string} password - Password
 * @returns {Object} Validation result with isValid and errors
 */
export function validatePassword(password) {
    const errors = [];
    
    if (password.length < 12) {
        errors.push('Password must be at least 12 characters long');
    }
    
    if (!/[A-Z]/.test(password)) {
        errors.push('Password must contain at least one uppercase letter');
    }
    
    if (!/[a-z]/.test(password)) {
        errors.push('Password must contain at least one lowercase letter');
    }
    
    if (!/\d/.test(password)) {
        errors.push('Password must contain at least one digit');
    }
    
    if (!/[^A-Za-z0-9]/.test(password)) {
        errors.push('Password must contain at least one special character');
    }
    
    return {
        isValid: errors.length === 0,
        errors: errors
    };
}

/**
 * Handle API errors consistently
 * @param {Error} error - Error object
 * @returns {string} User-friendly error message
 */
export function handleApiError(error) {
    // Network error
    if (!error.response) {
        return 'Network error. Please check your connection and try again.';
    }
    
    // Authentication error - clear token and redirect
    if (error.response.status === 401) {
        clearAuthToken();
        return 'Session expired. Please log in again.';
    }
    
    // Authorization error
    if (error.response.status === 403) {
        return 'Access forbidden. You do not have permission to perform this action.';
    }
    
    // Rate limit error
    if (error.response.status === 429) {
        return 'Too many requests. Please wait a moment and try again.';
    }
    
    // Server error
    if (error.response.status >= 500) {
        return 'Server error. Please try again later.';
    }
    
    // Validation error
    if (error.response.status === 400 || error.response.status === 422) {
        const detail = error.response.data?.detail;
        if (detail) {
            // Handle pydantic validation errors
            if (Array.isArray(detail)) {
                return detail.map(err => err.msg).join(', ');
            }
            return detail;
        }
        return 'Invalid request. Please check your input.';
    }
    
    // Default error message
    return error.response.data?.detail || 'An error occurred. Please try again.';
}

/**
 * Secure fetch wrapper with authentication
 * @param {string} url - API endpoint URL
 * @param {Object} options - Fetch options
 * @returns {Promise} Fetch promise
 */
export async function secureFetch(url, options = {}) {
    const headers = {
        'Content-Type': 'application/json',
        ...getAuthHeader(),
        ...options.headers
    };
    
    const config = {
        ...options,
        headers
    };
    
    try {
        const response = await fetch(url, config);
        
        // Handle 401 - clear token and throw error
        if (response.status === 401) {
            clearAuthToken();
            throw new Error('Authentication required');
        }
        
        return response;
    } catch (error) {
        throw error;
    }
}

/**
 * Setup axios interceptors for authentication
 * This should be called once during app initialization
 * @param {Object} axiosInstance - Axios instance
 */
export function setupAxiosInterceptors(axiosInstance) {
    // Request interceptor - add auth token
    axiosInstance.interceptors.request.use(
        (config) => {
            const token = getAuthToken();
            if (token) {
                config.headers.Authorization = `${getTokenType()} ${token}`;
            }
            return config;
        },
        (error) => {
            return Promise.reject(error);
        }
    );
    
    // Response interceptor - handle auth errors
    axiosInstance.interceptors.response.use(
        (response) => {
            return response;
        },
        (error) => {
            if (error.response?.status === 401) {
                clearAuthToken();
                // Optionally redirect to login
                // window.location.href = '/login';
            }
            return Promise.reject(error);
        }
    );
}
