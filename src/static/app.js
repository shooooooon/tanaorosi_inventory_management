// Main application entry point: app.js
import { client } from './js/core/api-client.js';
import { showNotification } from './js/core/notification.js';
import { showSection } from './js/utils/dom-helpers.js';
import { setupModalEventListeners, openModal, closeModal } from './js/utils/modal.js';

// Module Initializers
import { initDashboardModule } from './js/modules/dashboard.js';
import { initItemsModule } from './js/modules/items.js';
import { initInventoryModule } from './js/modules/inventory.js';
import { initReportsModule } from './js/modules/reports.js';
import { initCategoriesModule } from './js/modules/categories.js';

// --- State Management ---
const initializedModules = new Set();

const moduleInitializers = {
    'dashboard': initDashboardModule,
    'items': initItemsModule,
    'inventory': initInventoryModule,
    'reports': initReportsModule,
    'categories': initCategoriesModule,
};

// --- Logic ---
function onSectionShown(sectionName) {
    if (moduleInitializers[sectionName] && !initializedModules.has(sectionName)) {
        moduleInitializers[sectionName]();
        initializedModules.add(sectionName);
    }
}

function setupNavigation() {
    document.querySelector('.navigation').addEventListener('click', (e) => {
        if (e.target.matches('.nav-btn')) {
            const section = e.target.dataset.section;
            showSection(section, onSectionShown);
        }
    });
}

async function loadAndSetInventoryDate() {
    const result = await client.get('/inventory/current-date');
    const dateElement = document.getElementById('inventoryDateValue');

    if (result.success) {
        dateElement.textContent = result.formatted_date;
    } else {
        console.error('棚卸日の取得に失敗:', result.message);
        dateElement.textContent = '取得エラー';
    }
}

function setupSharedEventListeners() {
    const dateForm = document.getElementById('dateForm');
    document.getElementById('editDateBtn').addEventListener('click', () => openModal('dateModal'));
    dateForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const newDate = new FormData(dateForm).get('newInventoryDate');
        const result = await client.put('/inventory/current-date', { inventory_date: newDate });

        if (result.success) {
            showNotification(result.message, 'success');
            document.getElementById('inventoryDateValue').textContent = result.formatted_date;
            closeModal();

            // ダッシュボードが初期化済みであれば再読み込み
            if (initializedModules.has('dashboard')) {
                const { loadDashboardData } = await import('./js/modules/dashboard.js');
                loadDashboardData();
            }
        } else {
            showNotification(result.message || '棚卸日の更新に失敗しました', 'error');
        }
    });
}

// --- Initialization ---
document.addEventListener('DOMContentLoaded', () => {
    console.log('Modular Inventory System Loaded!');
    
    setupNavigation();
    setupModalEventListeners();
    setupSharedEventListeners();

    loadAndSetInventoryDate();

    // Show initial section
    showSection('dashboard', onSectionShown);
});