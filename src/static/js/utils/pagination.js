// utils/pagination.js

export function updatePagination(containerId, pagination, loadFunction) {
    const container = document.getElementById(containerId);
    if (!container) return;

    if (!pagination || pagination.pages <= 1) {
        container.innerHTML = '';
        return;
    }

    let html = '';

    // Previous button
    html += `<button class="pagination-btn" data-action="prev" ${!pagination.has_prev ? 'disabled' : ''}>前へ</button>`;

    // Page numbers
    const startPage = Math.max(1, pagination.page - 2);
    const endPage = Math.min(pagination.pages, pagination.page + 2);

    for (let i = startPage; i <= endPage; i++) {
        html += `<button class="pagination-btn ${i === pagination.page ? 'active' : ''}" data-page="${i}">${i}</button>`;
    }

    // Next button
    html += `<button class="pagination-btn" data-action="next" ${!pagination.has_next ? 'disabled' : ''}>次へ</button>`;

    container.innerHTML = html;

    // Add event listeners
    const prevButton = container.querySelector('[data-action="prev"]');
    if (prevButton && !prevButton.disabled) {
        prevButton.addEventListener('click', () => loadFunction(pagination.page - 1));
    }

    const nextButton = container.querySelector('[data-action="next"]');
    if (nextButton && !nextButton.disabled) {
        nextButton.addEventListener('click', () => loadFunction(pagination.page + 1));
    }

    container.querySelectorAll('button[data-page]').forEach(btn => {
        btn.addEventListener('click', (e) => loadFunction(parseInt(e.target.dataset.page)));
    });
}