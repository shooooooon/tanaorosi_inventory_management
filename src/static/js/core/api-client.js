// core/api-client.js
import { showLoading, hideLoading, showNotification } from './notification.js';

const API_BASE = '/api';

async function apiFetch(endpoint, options = {}) {
    showLoading();
    try {
        const response = await fetch(`${API_BASE}${endpoint}`, {
            ...options,
            headers: {
                'Content-Type': 'application/json',
                ...options.headers,
            },
        });

        if (!response.ok) {
            let errorMessage = `HTTP error! status: ${response.status}`;
            try {
                const errorData = await response.json();
                errorMessage = errorData.message || errorMessage;
            } catch (e) {
                // Ignore if response is not JSON
            }
            throw new Error(errorMessage);
        }
        
        // For DELETE or other methods that might not return a body
        const contentType = response.headers.get("content-type");
        if (contentType && contentType.indexOf("application/json") !== -1) {
            return await response.json();
        } else {
            return { success: true }; 
        }

    } catch (error) {
        console.error('API Fetch Error:', error);
        showNotification(error.message || '通信エラーが発生しました', 'error');
        // Return a consistent error structure
        return { success: false, message: error.message };
    } finally {
        hideLoading();
    }
}

export const client = {
    get: (endpoint) => apiFetch(endpoint),
    post: (endpoint, data) => apiFetch(endpoint, { method: 'POST', body: JSON.stringify(data) }),
    put: (endpoint, data) => apiFetch(endpoint, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (endpoint) => apiFetch(endpoint, { method: 'DELETE' }),
};
