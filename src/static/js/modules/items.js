// modules/items.js
import { client } from '../core/api-client.js';
import { showNotification } from '../core/notification.js';
import { updatePagination } from '../utils/pagination.js';
import { openModal, closeModal } from '../utils/modal.js';

let items = [];
let currentPage = 1;
const itemsPerPage = 20;

// DOM Elements
const tableBody = document.getElementById('itemsTableBody');
const searchInput = document.getElementById('itemSearchInput');
const categoryFilter = document.getElementById('categoryFilter');
const itemModal = document.getElementById('itemModal');
const itemForm = document.getElementById('itemForm');
const itemModalTitle = document.getElementById('itemModalTitle');
const itemIdInput = document.getElementById('itemId');

async function loadItems(page = 1, search = '') {
    const category = categoryFilter.value;
    const params = new URLSearchParams({
        page: page,
        per_page: itemsPerPage,
        search: search,
        category: category
    });

    const result = await client.get(`/items?${params}`);

    if (result.success) {
        items = result.items;
        updateItemsTable();
        updatePagination('itemsPagination', result.pagination, (p) => loadItems(p, search));
        currentPage = page;
    }
}

function updateItemsTable() {
    if (!tableBody) return;
    tableBody.innerHTML = items.length === 0
        ? '<tr><td colspan="8" class="text-center text-muted">データがありません</td></tr>'
        : items.map(item => `
            <tr>
                <td>${item.item_code}</td>
                <td>${item.item_name}</td>
                <td>${item.unit}</td>
                <td class="text-right">¥${item.unit_price.toLocaleString()}</td>
                <td>${item.category}</td>
                <td>${item.manufacturer || ''}</td>
                <td>${item.supplier || ''}</td>
                <td class="no-print">
                    <button class="btn btn-secondary btn-sm btn-edit-item" data-id="${item.id}">編集</button>
                    <button class="btn btn-danger btn-sm btn-delete-item" data-id="${item.id}">削除</button>
                </td>
            </tr>
        `).join('');
}

async function handleFormSubmit(e) {
    e.preventDefault();
    const formData = new FormData(itemForm);
    const itemId = formData.get('itemId');
    const rawData = Object.fromEntries(formData.entries());
    
    // フロントエンドのフィールド名をバックエンド形式に変換
    const data = {
        item_code: rawData.itemCode,
        item_name: rawData.itemName,
        unit: rawData.unit,
        unit_price: parseFloat(rawData.unitPrice),
        category: rawData.category,
        manufacturer: rawData.manufacturer || '',
        supplier: rawData.supplier || ''
    };
    
    // 更新の場合はIDも含める
    if (itemId) {
        data.id = parseInt(itemId);
    }

    const result = itemId
        ? await client.put(`/items/${itemId}`, data)
        : await client.post('/items', data);

    if (result.success) {
        showNotification(itemId ? '品目を更新しました' : '品目を追加しました', 'success');
        closeModal();
        // カテゴリフィルターを保持して再読み込み
        loadItems(currentPage, searchInput.value);
        loadCategoriesForSelect(); // Reload categories in case a new one was added
    }
}

async function openEditModal(itemId) {
    const result = await client.get(`/items/${itemId}`);
    if (result.success) {
        await loadCategoriesForModal(); // Load categories first
        await loadUnitsForModal(); // Load units too
        itemModalTitle.textContent = '品目を編集';
        itemIdInput.value = result.item.id;
        
        // Map API field names to form field names
        const fieldMapping = {
            'item_code': 'itemCode',
            'item_name': 'itemName', 
            'unit_price': 'unitPrice',
            'unit': 'unit',
            'category': 'category',
            'manufacturer': 'manufacturer',
            'supplier': 'supplier'
        };
        
        for (const [apiField, formField] of Object.entries(fieldMapping)) {
            const input = itemForm.elements[formField];
            if (input && result.item[apiField] !== undefined) {
                input.value = result.item[apiField];
            }
        }
        
        // Special handling for category select
        const categorySelect = document.getElementById('itemCategory');
        if (categorySelect && result.item.category) {
            categorySelect.value = result.item.category;
        }
        
        openModal('itemModal');
    }
}

function openAddModal() {
    itemModalTitle.textContent = '品目を追加';
    itemForm.reset();
    itemIdInput.value = '';
    loadCategoriesForModal(); // Ensure categories are loaded
    loadUnitsForModal(); // Ensure units are loaded
    openModal('itemModal');
}

async function deleteItem(itemId) {
    if (!confirm('この品目を削除しますか？')) return;

    const result = await client.delete(`/items/${itemId}`);
    if (result.success) {
        showNotification('品目を削除しました', 'success');
        // カテゴリフィルターを保持して再読み込み
        loadItems(currentPage, searchInput.value);
    }
}

async function generateItemCode() {
    const result = await client.post('/items/generate-code');
    if (result.success) {
        itemForm.elements.itemCode.value = result.item_code;
        showNotification('13桁品目コードを生成しました', 'success');
    }
}

async function loadCategoriesForSelect() {
    const result = await client.get('/items/categories');
    if (result.success && categoryFilter) {
        categoryFilter.innerHTML = '<option value="">すべてのカテゴリー</option>' +
            result.categories.map(cat => `<option value="${cat}">${cat}</option>`).join('');
    }
}

async function loadCategoriesForModal() {
    const result = await client.get('/items/categories');
    const categorySelect = document.getElementById('itemCategory');
    if (result.success && categorySelect) {
        categorySelect.innerHTML = '<option value="">カテゴリーを選択</option>' +
            result.categories.map(cat => `<option value="${cat}">${cat}</option>`).join('');
    }
}

async function loadUnitsForModal() {
    const result = await client.get('/items/units');
    const unitSelect = document.getElementById('unit');
    if (result.success && unitSelect) {
        unitSelect.innerHTML = '<option value="">単位を選択</option>' +
            result.units.map(unit => `<option value="${unit}">${unit}</option>`).join('');
    }
}

// Initial load and event listeners for this module
export function initItemsModule() {
    loadItems();
    loadCategoriesForSelect();
    loadCategoriesForModal();
    loadUnitsForModal();

    searchInput.addEventListener('input', (e) => {
        setTimeout(() => loadItems(1, e.target.value), 300);
    });

    categoryFilter.addEventListener('change', () => {
        loadItems(1, searchInput.value);
    });

    document.getElementById('clearSearchBtn').addEventListener('click', () => {
        searchInput.value = '';
        // カテゴリフィルターを保持して再読み込み（検索のみクリア）
        loadItems(1, '');
    });

    document.getElementById('addItemBtn').addEventListener('click', openAddModal);
    
    document.getElementById('generateCodeBtn').addEventListener('click', generateItemCode);

    tableBody.addEventListener('click', (e) => {
        if (e.target.classList.contains('btn-delete-item')) {
            deleteItem(e.target.dataset.id);
        }
        if (e.target.classList.contains('btn-edit-item')) {
            openEditModal(e.target.dataset.id);
        }
    });

    itemForm.addEventListener('submit', handleFormSubmit);
}