// modules/dashboard.js
import { client } from '../core/api-client.js';

// DOM Elements
const totalItemsEl = document.getElementById('totalItems');
const inventoriedItemsEl = document.getElementById('inventoriedItems');
const progressRateEl = document.getElementById('progressRate');
const totalAmountEl = document.getElementById('totalAmount');
const categoryProgressEl = document.getElementById('categoryProgress');
const recentRecordsEl = document.getElementById('recentRecords');

async function loadDashboardData() {
    const result = await client.get('/inventory/dashboard');
    if (result.success) {
        updateDashboardStats(result.dashboard);
        updateCategoryProgress(result.dashboard.category_progress);
        updateRecentRecords(result.dashboard.recent_records);
    }
}

function updateDashboardStats(dashboard) {
    totalItemsEl.textContent = dashboard.total_items || 0;
    inventoriedItemsEl.textContent = dashboard.inventoried_items || 0;
    progressRateEl.textContent = `${dashboard.progress_rate || 0}%`;
    totalAmountEl.textContent = `¥${(dashboard.total_amount || 0).toLocaleString()}`;
}

function updateCategoryProgress(categoryProgress) {
    if (!categoryProgress || categoryProgress.length === 0) {
        categoryProgressEl.innerHTML = '<p class="text-muted">データがありません</p>';
        return;
    }
    categoryProgressEl.innerHTML = categoryProgress.map(category => `
        <div class="category-item">
            <div class="category-name">${category.category}</div>
            <div class="category-stats">
                <span>${category.inventoried_items}/${category.total_items}品目</span>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${category.progress}%"></div>
                </div>
                <span>${category.progress}%</span>
            </div>
        </div>
    `).join('');
}

function updateRecentRecords(recentRecords) {
    if (!recentRecords || recentRecords.length === 0) {
        recentRecordsEl.innerHTML = '<p class="text-muted">記録がありません</p>';
        return;
    }
    recentRecordsEl.innerHTML = recentRecords.map(record => `
        <div class="recent-item">
            <div class="recent-info">
                <div class="recent-item-name">${record.item_name}</div>
                <div class="recent-item-details">
                    ${record.item_code} | ${record.quantity}${record.unit} | ${record.inventory_date}
                </div>
            </div>
            <div class="recent-amount">¥${(record.total_amount || 0).toLocaleString()}</div>
        </div>
    `).join('');
}

export { loadDashboardData };

export function initDashboardModule() {
    loadDashboardData();
}
