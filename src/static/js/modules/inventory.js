// modules/inventory.js
import { client } from '../core/api-client.js';
import { showNotification } from '../core/notification.js';
import { updatePagination } from '../utils/pagination.js';

let selectedItem = null;
let selectedIndex = -1;
let searchTimeout = null;

// DOM Elements
const inventoryForm = document.getElementById('inventoryForm');
const itemCodeInput = document.getElementById('itemCodeInput');
const itemNameDisplay = document.getElementById('itemNameDisplay');
const unitDisplay = document.getElementById('unitDisplay');
const quantityInput = document.getElementById('quantityInput');
const amountDisplay = document.getElementById('amountDisplay');
const autocompleteResults = document.getElementById('autocompleteResults');
const recordsTableBody = document.getElementById('recordsTableBody');
const inventoryCategoryFilter = document.getElementById('inventoryCategoryFilter');

// Functions
async function handleItemCodeInput(e) {
    const query = e.target.value.trim();

    // 検索文字数制限を2文字以上に変更
    if (query.length < 2) {
        hideAutocomplete();
        return;
    }

    // 検索遅延を500msに調整（デバウンス）
    if (searchTimeout) {
        clearTimeout(searchTimeout);
    }

    searchTimeout = setTimeout(async () => {
        const category = inventoryCategoryFilter ? inventoryCategoryFilter.value : '';
        const result = await client.get(`/items/search?q=${encodeURIComponent(query)}&category=${encodeURIComponent(category)}&limit=15`);
        if (result.success) {
            showAutocomplete(result.items, result.total_count, result.showing_count);
        }
    }, 500);
}

function showAutocomplete(items, totalCount = 0, showingCount = 0) {
    if (!items || items.length === 0) {
        hideAutocomplete();
        return;
    }

    selectedIndex = -1; // リセット

    // 検索結果件数表示を追加
    const countDisplay = totalCount > showingCount
        ? `<div class="search-count">検索結果: ${totalCount}件中${showingCount}件表示</div>`
        : `<div class="search-count">検索結果: ${totalCount}件</div>`;

    autocompleteResults.innerHTML = countDisplay + items.map((item, index) => `
        <div class="autocomplete-item" data-index="${index}">
            <div><strong>${item.item_code}</strong> - ${item.item_name}</div>
            <div style="font-size: 0.8em; color: #666;">
                ${item.unit} | ¥${item.unit_price.toLocaleString()} | ${item.category}
                ${item.manufacturer ? ` | ${item.manufacturer}` : ''}
                ${item.supplier ? ` | ${item.supplier}` : ''}
            </div>
        </div>
    `).join('');
    autocompleteResults.classList.add('show');
    autocompleteResults._items = items; // Store items data
}

function hideAutocomplete() {
    autocompleteResults.classList.remove('show');
    selectedIndex = -1;
}

function highlightItem(index) {
    const items = autocompleteResults.querySelectorAll('.autocomplete-item');
    items.forEach((item, i) => {
        if (i === index) {
            item.classList.add('highlighted');
            item.scrollIntoView({ block: 'nearest' });
        } else {
            item.classList.remove('highlighted');
        }
    });
}

function handleKeyboardNavigation(e) {
    const items = autocompleteResults._items;
    if (!items || items.length === 0) return;

    switch (e.key) {
        case 'ArrowDown':
            e.preventDefault();
            selectedIndex = Math.min(selectedIndex + 1, items.length - 1);
            highlightItem(selectedIndex);
            break;
        case 'ArrowUp':
            e.preventDefault();
            selectedIndex = Math.max(selectedIndex - 1, -1);
            if (selectedIndex === -1) {
                // 選択解除
                const items = autocompleteResults.querySelectorAll('.autocomplete-item');
                items.forEach(item => item.classList.remove('highlighted'));
            } else {
                highlightItem(selectedIndex);
            }
            break;
        case 'Enter':
            e.preventDefault();
            if (selectedIndex >= 0 && selectedIndex < items.length) {
                selectAutocompleteItem(selectedIndex);
            }
            break;
        case 'Escape':
            e.preventDefault();
            hideAutocomplete();
            break;
    }
}

function selectAutocompleteItem(index) {
    const item = autocompleteResults._items[index];
    if (item) {
        selectedItem = item;
        if (itemCodeInput) itemCodeInput.value = item.item_code;
        if (itemNameDisplay) itemNameDisplay.value = item.item_name;
        if (unitDisplay) unitDisplay.value = item.unit;
        calculateAmount();
        hideAutocomplete();
        if (quantityInput) quantityInput.focus();
    }
}

function calculateAmount() {
    if (!selectedItem) return;
    const quantity = parseFloat(quantityInput?.value) || 0;
    const amount = quantity * selectedItem.unit_price;
    if (amountDisplay) {
        amountDisplay.value = `¥${amount.toLocaleString()}`;
    }
}

async function handleInventorySubmit(e) {
    e.preventDefault();
    if (!selectedItem) {
        showNotification('品目を選択してください', 'warning');
        return;
    }
    const formData = new FormData(inventoryForm);
    const data = {
        inventory_date: formData.get('inventoryDate'),
        item_code: selectedItem.item_code,
        quantity: parseFloat(formData.get('quantity')),
        unit_price: selectedItem.unit_price
    };
    const result = await client.post('/inventory/records', data);
    if (result.success) {
        showNotification('棚卸記録を保存しました', 'success');
        clearInventoryForm();
        loadInventoryRecords();
    }
}

function clearInventoryForm() {
    // 現在の日付を保存
    const currentDate = document.getElementById('inventoryDate').value;
    if (currentDate) {
        localStorage.setItem('lastInventoryDate', currentDate);
    }

    inventoryForm.reset();

    // 日付を復元（保存済みの日付または今日の日付）
    const savedDate = localStorage.getItem('lastInventoryDate');
    if (savedDate) {
        document.getElementById('inventoryDate').value = savedDate;
    } else {
        // 初回は今日の日付を設定
        const today = new Date().toISOString().split('T')[0];
        document.getElementById('inventoryDate').value = today;
        localStorage.setItem('lastInventoryDate', today);
    }

    selectedItem = null;
    itemNameDisplay.value = '';
    unitDisplay.value = '';
    amountDisplay.value = '';
    itemCodeInput.focus();
}

async function loadInventoryRecords(page = 1) {
    const params = new URLSearchParams({
        page: page,
        per_page: 20,
        start_date: document.getElementById('startDateFilter')?.value || '',
        end_date: document.getElementById('endDateFilter')?.value || '',
        category: document.getElementById('recordCategoryFilter')?.value || ''
    });
    const result = await client.get(`/inventory/records?${params}`);
    if (result.success) {
        updateRecordsTable(result.records, result.pagination);
        updatePagination('recordsPagination', result.pagination, loadInventoryRecords);
    }
}

function updateRecordsTable(records, pagination) {
    recordsTableBody.innerHTML = records.length === 0
        ? '<tr><td colspan="10" class="text-center text-muted">データがありません</td></tr>'
        : records.map((record, index) => `
            <tr data-record-id="${record.id}">
                <td>${index + 1 + ((pagination.page - 1) * pagination.per_page)}</td>
                <td>${record.inventory_date}</td>
                <td>${record.item_code}</td>
                <td>${record.item_name || ''}</td>
                <td class="text-right">${record.quantity}</td>
                <td>${record.unit || ''}</td>
                <td class="text-right">¥${(record.unit_price || 0).toLocaleString()}</td>
                <td class="text-right">¥${(record.total_amount || 0).toLocaleString()}</td>
                <td>${record.category || ''}</td>
                <td class="no-print">
                    <button class="btn btn-secondary btn-sm btn-edit-record" data-id="${record.id}" data-quantity="${record.quantity}">編集</button>
                    <button class="btn btn-danger btn-sm btn-delete-record" data-id="${record.id}">削除</button>
                </td>
            </tr>
        `).join('');
}

async function deleteRecord(recordId) {
    if (!confirm('この棚卸記録を削除しますか？')) return;
    const result = await client.delete(`/inventory/records/${recordId}`);
    if (result.success) {
        showNotification('棚卸記録を削除しました', 'success');
        loadInventoryRecords();
    }
}

async function editRecord(recordId, currentQuantity) {
    const newQuantityStr = prompt('新しい数量を入力してください:', currentQuantity);
    if (newQuantityStr === null) return;
    const newQuantity = parseFloat(newQuantityStr);
    if (isNaN(newQuantity) || newQuantity < 0) {
        showNotification('無効な数量です', 'error');
        return;
    }
    const result = await client.put(`/inventory/records/${recordId}`, { quantity: newQuantity });
    if (result.success) {
        showNotification('記録を更新しました', 'success');
        loadInventoryRecords();
    }
}

async function loadCategoriesForFilter() {
    try {
        const result = await client.get('/items/categories');
        if (result.success) {
            // 検索用カテゴリーフィルター
            if (inventoryCategoryFilter) {
                inventoryCategoryFilter.innerHTML = '<option value="">すべてのカテゴリー</option>';
                result.categories.forEach(category => {
                    const option = document.createElement('option');
                    const categoryName = typeof category === 'string' ? category : category.name;
                    option.value = categoryName;
                    option.textContent = categoryName;
                    inventoryCategoryFilter.appendChild(option);
                });
            }

            // 記録フィルター用カテゴリーフィルター
            const recordCategoryFilter = document.getElementById('recordCategoryFilter');
            if (recordCategoryFilter) {
                recordCategoryFilter.innerHTML = '<option value="">すべてのカテゴリー</option>';
                result.categories.forEach(category => {
                    const option = document.createElement('option');
                    const categoryName = typeof category === 'string' ? category : category.name;
                    option.value = categoryName;
                    option.textContent = categoryName;
                    recordCategoryFilter.appendChild(option);
                });
            }
        }
    } catch (error) {
        console.error('カテゴリー読み込みエラー:', error);
    }
}

function initializeDateInput() {
    const dateInput = document.getElementById('inventoryDate');
    if (dateInput) {
        // 保存済みの日付を復元、無ければ今日の日付を設定
        const savedDate = localStorage.getItem('lastInventoryDate');
        if (savedDate) {
            dateInput.value = savedDate;
        } else {
            const today = new Date().toISOString().split('T')[0];
            dateInput.value = today;
            localStorage.setItem('lastInventoryDate', today);
        }
    }
}

export function initInventoryModule() {
    // 初回表示時の日付復元
    initializeDateInput();

    loadInventoryRecords();
    loadCategoriesForFilter();

    if (itemCodeInput) {
        itemCodeInput.addEventListener('input', handleItemCodeInput);
        itemCodeInput.addEventListener('keydown', handleKeyboardNavigation);
    }

    if (quantityInput) {
        quantityInput.addEventListener('input', calculateAmount);
    }

    if (inventoryForm) {
        inventoryForm.addEventListener('submit', handleInventorySubmit);
    }

    const clearFormBtn = document.getElementById('clearFormBtn');
    if (clearFormBtn) {
        clearFormBtn.addEventListener('click', clearInventoryForm);
    }

    const applyFilterBtn = document.getElementById('applyFilterBtn');
    if (applyFilterBtn) {
        applyFilterBtn.addEventListener('click', () => loadInventoryRecords(1));
    }

    // カテゴリーフィルター変更時の検索実行
    if (inventoryCategoryFilter) {
        inventoryCategoryFilter.addEventListener('change', () => {
            if (itemCodeInput.value.trim().length >= 2) {
                handleItemCodeInput({ target: itemCodeInput });
            }
        });
    }

    autocompleteResults.addEventListener('mousedown', (e) => {
        const itemElement = e.target.closest('.autocomplete-item');
        if (itemElement) {
            selectAutocompleteItem(parseInt(itemElement.dataset.index));
        }
    });

    // マウスオーバーでハイライト
    autocompleteResults.addEventListener('mouseover', (e) => {
        const itemElement = e.target.closest('.autocomplete-item');
        if (itemElement) {
            selectedIndex = parseInt(itemElement.dataset.index);
            highlightItem(selectedIndex);
        }
    });

    recordsTableBody.addEventListener('click', (e) => {
        const target = e.target;
        if (target.classList.contains('btn-delete-record')) {
            deleteRecord(target.dataset.id);
        }
        if (target.classList.contains('btn-edit-record')) {
            editRecord(target.dataset.id, target.dataset.quantity);
        }
    });
}