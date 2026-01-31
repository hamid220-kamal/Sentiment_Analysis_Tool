// API Configuration
const API_BASE_URL = 'http://127.0.0.1:8000';

// API Client
const api = {
    /**
     * Predict sentiment for single text
     */
    async predict(text, saveToHistory = true) {
        const response = await fetch(`${API_BASE_URL}/api/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                text,
                save_to_history: saveToHistory
            })
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Prediction failed');
        }

        return response.json();
    },

    /**
     * Predict sentiment for batch (file upload)
     */
    async predictBatch(file) {
        const formData = new FormData();
        formData.append('file', file);

        const response = await fetch(`${API_BASE_URL}/api/predict-batch`, {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'Batch prediction failed');
        }

        return response.json();
    },

    /**
     * Get prediction history
     */
    async getHistory(limit = 20) {
        const response = await fetch(`${API_BASE_URL}/api/history?limit=${limit}`);

        if (!response.ok) {
            throw new Error('Failed to fetch history');
        }

        return response.json();
    },

    /**
     * Get statistics and analytics
     */
    async getStats() {
        const response = await fetch(`${API_BASE_URL}/api/stats`);

        if (!response.ok) {
            throw new Error('Failed to fetch statistics');
        }

        return response.json();
    },

    /**
     * Delete single prediction
     */
    async deletePrediction(id) {
        const response = await fetch(`${API_BASE_URL}/api/history/${id}`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to delete prediction');
        }

        return response.json();
    },

    /**
     * Clear all history
     */
    async clearHistory() {
        const response = await fetch(`${API_BASE_URL}/api/history`, {
            method: 'DELETE'
        });

        if (!response.ok) {
            throw new Error('Failed to clear history');
        }

        return response.json();
    }
};
