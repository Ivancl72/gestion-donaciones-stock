// Main JavaScript file for Logística de Donaciones

// Initialize when DOM is ready
document.addEventListener('DOMContentLoaded', function() {
    // Add any global initialization here
    console.log('Logística de Donaciones - Loaded');
    
    // Initialize tooltips if needed
    initTooltips();
    
    // Initialize mobile menu if needed
    initMobileMenu();
});

// Tooltips initialization
function initTooltips() {
    // Add tooltip functionality if needed
    const elementsWithTooltip = document.querySelectorAll('[data-tooltip]');
    elementsWithTooltip.forEach(element => {
        element.addEventListener('mouseenter', showTooltip);
        element.addEventListener('mouseleave', hideTooltip);
    });
}

function showTooltip(e) {
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = e.target.getAttribute('data-tooltip');
    tooltip.style.position = 'absolute';
    tooltip.style.backgroundColor = '#333';
    tooltip.style.color = '#fff';
    tooltip.style.padding = '5px 10px';
    tooltip.style.borderRadius = '4px';
    tooltip.style.fontSize = '12px';
    tooltip.style.zIndex = '1000';
    document.body.appendChild(tooltip);
    
    const rect = e.target.getBoundingClientRect();
    tooltip.style.top = rect.bottom + 5 + 'px';
    tooltip.style.left = rect.left + 'px';
    
    e.target._tooltip = tooltip;
}

function hideTooltip(e) {
    if (e.target._tooltip) {
        e.target._tooltip.remove();
        delete e.target._tooltip;
    }
}

// Mobile menu initialization
function initMobileMenu() {
    // Add mobile menu functionality if needed
    const mobileMenuButton = document.querySelector('[data-mobile-menu-toggle]');
    if (mobileMenuButton) {
        mobileMenuButton.addEventListener('click', toggleMobileMenu);
    }
}

function toggleMobileMenu() {
    const mobileMenu = document.querySelector('[data-mobile-menu]');
    if (mobileMenu) {
        mobileMenu.classList.toggle('hidden');
    }
}

// HTMX event listeners
document.body.addEventListener('htmx:beforeRequest', function(evt) {
    // Show loading indicator
    showLoading();
});

document.body.addEventListener('htmx:afterRequest', function(evt) {
    // Hide loading indicator
    hideLoading();
});

function showLoading() {
    const loadingIndicator = document.createElement('div');
    loadingIndicator.id = 'loading-indicator';
    loadingIndicator.className = 'fixed top-0 left-0 w-full h-1 bg-blue-500 z-50';
    loadingIndicator.style.animation = 'loading 1s ease-in-out infinite';
    document.body.appendChild(loadingIndicator);
}

function hideLoading() {
    const loadingIndicator = document.getElementById('loading-indicator');
    if (loadingIndicator) {
        loadingIndicator.remove();
    }
}

// Add loading animation
const style = document.createElement('style');
style.textContent = `
    @keyframes loading {
        0% { width: 0%; }
        50% { width: 50%; }
        100% { width: 100%; }
    }
`;
document.head.appendChild(style);

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('es-ES', {
        year: 'numeric',
        month: 'long',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// Export functions for use in other files
window.LogisticaDonaciones = {
    formatDate,
    debounce,
    showLoading,
    hideLoading
};
