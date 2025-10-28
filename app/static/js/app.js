// FAIR Calculator - Main JavaScript

// API helper functions
async function apiCall(url, method = 'GET', data = null) {
    const options = {
        method: method,
        headers: {
            'Content-Type': 'application/json',
        }
    };

    if (data) {
        options.body = JSON.stringify(data);
    }

    try {
        const response = await fetch(url, options);
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.error || 'API request failed');
        }
        return await response.json();
    } catch (error) {
        console.error('API Error:', error);
        alert('Error: ' + error.message);
        throw error;
    }
}

// Modal functions
function showScenarioBuilder() {
    document.getElementById('scenario-modal').style.display = 'block';
}

function closeModal() {
    document.getElementById('scenario-modal').style.display = 'none';
    document.getElementById('scenario-form').reset();
}

function closeResultsModal() {
    document.getElementById('results-modal').style.display = 'none';
}

// Close modals when clicking outside
window.onclick = function(event) {
    const scenarioModal = document.getElementById('scenario-modal');
    const resultsModal = document.getElementById('results-modal');

    if (event.target === scenarioModal) {
        closeModal();
    }
    if (event.target === resultsModal) {
        closeResultsModal();
    }
}

// Format currency
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(value);
}

// Format number
function formatNumber(value, decimals = 2) {
    return new Intl.NumberFormat('en-US', {
        minimumFractionDigits: decimals,
        maximumFractionDigits: decimals
    }).format(value);
}

// Export library
async function exportLibrary() {
    try {
        window.location.href = '/api/export/library';
    } catch (error) {
        console.error('Export error:', error);
    }
}

// Show loading spinner
function showLoading(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = '<div class="spinner"></div>';
}

// Hide loading spinner
function hideLoading(elementId) {
    const element = document.getElementById(elementId);
    element.innerHTML = '';
}
