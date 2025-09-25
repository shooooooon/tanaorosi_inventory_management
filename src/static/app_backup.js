// 改善版在庫管理システム - メインJavaScript

// グローバル変数
let currentSection = 'dashboard';
let currentPage = 1;
let itemsPerPage = 20;
let searchTimeout = null;
let selectedItem = null;

// API基本URL
const API_BASE = '/api';

// DOM読み込み完了時の初期化
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// アプリケーション初期化
function initializeApp() {
    setupEventListeners();
    loadInventoryDate();
    loadDashboardData();
    loadCategories();
    loadUnits();
    showSection('dashboard');
}

// イベントリスナーの設定
function setupEventListeners() {
    // ナビゲーション
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const section = e.target.dataset.section;
            showSection(section);
        });
    });

    // リアルタイム検索
    const searchInput = document.getElementById('itemSearchInput');
    if (searchInput) {
        searchInput.addEventListener('input', handleRealtimeSearch);
        searchInput.addEventListener('keydown', handleSearchKeydown);
    }

    // 検索クリア
    const clearSearchBtn = document.getElementById('clearSearchBtn');
    if (clearSearchBtn) {
        clearSearchBtn.addEventListener('click', clearSearch);
    }

    // カテゴリーフィルター
    const categoryFilter = document.getElementById('categoryFilter');
    if (categoryFilter) {
        categoryFilter.addEventListener('change', loadItems);
    }

    // 品目追加ボタン
    const addItemBtn = document.getElementById('addItemBtn');
    if (addItemBtn) {
        addItemBtn.addEventListener('click', () => openItemModal());
    }

    // 品目フォーム
    const itemForm = document.getElementById('itemForm');
    if (itemForm) {
        itemForm.addEventListener('submit', handleItemSubmit);
    }

    // カテゴリーフォーム
    const categoryForm = document.getElementById('categoryForm');
    if (categoryForm) {
        categoryForm.addEventListener('submit', handleCategorySubmit);
    }

    // 品目コード自動生成
    const generateCodeBtn = document.getElementById('generateCodeBtn');
    if (generateCodeBtn) {
        generateCodeBtn.addEventListener('click', generateItemCode);
    }

    // 棚卸フォーム
    const inventoryForm = document.getElementById('inventoryForm');
    if (inventoryForm) {
        inventoryForm.addEventListener('submit', handleInventorySubmit);
    }

    // 品目コード入力（オートコンプリート）
    const itemCodeInput = document.getElementById('itemCodeInput');
    if (itemCodeInput) {
        itemCodeInput.addEventListener('input', handleItemCodeInput);
        itemCodeInput.addEventListener('keydown', handleItemCodeKeydown);
        itemCodeInput.addEventListener('blur', hideAutocomplete);
    }

    // 数量入力（金額計算）
    const quantityInput = document.getElementById('quantityInput');
    if (quantityInput) {
        quantityInput.addEventListener('input', calculateAmount);
        quantityInput.addEventListener('keydown', handleQuantityKeydown);
    }

    // 数量増減ボタン
    document.addEventListener('click', (e) => {
        if (e.target.classList.contains('quantity-decrease')) {
            handleQuantityAdjustment(e.target, -1);
        } else if (e.target.classList.contains('quantity-increase')) {
            handleQuantityAdjustment(e.target, 1);
        } else if (e.target.classList.contains('edit-alert-btn')) {
            toggleAlertEdit(e.target);
        } else if (e.target.classList.contains('inline-edit-save')) {
            saveAlertQuantity(e.target);
        } else if (e.target.classList.contains('inline-edit-cancel')) {
            cancelAlertEdit(e.target);
        }
    });

    // フォームクリア
    const clearFormBtn = document.getElementById('clearFormBtn');
    if (clearFormBtn) {
        clearFormBtn.addEventListener('click', clearInventoryForm);
    }

    // フィルター適用
    const applyFilterBtn = document.getElementById('applyFilterBtn');
    if (applyFilterBtn) {
        applyFilterBtn.addEventListener('click', loadInventoryRecords);
    }

    // レポートフォーム
    const reportForm = document.getElementById('reportForm');
    if (reportForm) {
        reportForm.addEventListener('submit', handleReportSubmit);
    }

    // CSV出力
    const exportCsvBtn = document.getElementById('exportCsvBtn');
    if (exportCsvBtn) {
        exportCsvBtn.addEventListener('click', exportToCsv);
    }

    // 印刷
    const printReportBtn = document.getElementById('printReportBtn');
    if (printReportBtn) {
        printReportBtn.addEventListener('click', printReport);
    }

    // モーダル関連
    setupModalEvents();
}

// セクション表示
function showSection(sectionName) {
    // 全セクションを非表示
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });

    // ナビゲーションボタンの状態更新
    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    // 指定セクションを表示
    const targetSection = document.getElementById(sectionName);
    const targetBtn = document.querySelector(`[data-section="${sectionName}"]`);
    
    if (targetSection && targetBtn) {
        targetSection.classList.add('active');
        targetBtn.classList.add('active');
        currentSection = sectionName;

        // セクション別の初期化処理
        switch (sectionName) {
            case 'dashboard':
                loadDashboardData();
                loadSummaryData();
                break;
            case 'items':
                loadItems();
                break;
            case 'categories':
                loadCategoriesUsage();
                break;
            case 'inventory':
                loadInventoryRecords();
                setDefaultInventoryDate();
                // 品目コード入力欄にフォーカス（バーコードリーダー対応）
                setTimeout(() => {
                    if (currentSection === 'inventory') { // セクションが変わっていないことを確認
                        const itemCodeInput = document.getElementById('itemCodeInput');
                        if (itemCodeInput) {
                            itemCodeInput.focus();
                        }
                    }
                }, 300);
                break;
            case 'reports':
                setDefaultReportDates();
                break;
        }
    }
}

// 棚卸日の読み込み
async function loadInventoryDate() {
    try {
        const response = await fetch(`${API_BASE}/inventory/current-date`);
        const data = await response.json();
        
        if (data.success) {
            const dateElement = document.getElementById('inventoryDateValue');
            if (dateElement) {
                dateElement.textContent = data.formatted_date;
            }
        }
    } catch (error) {
        console.error('棚卸日の取得に失敗:', error);
    }
}

// ダッシュボードデータの読み込み
async function loadDashboardData() {
    try {
        showLoading();
        const response = await fetch(`${API_BASE}/inventory/dashboard`);
        const data = await response.json();
        
        if (data.success) {
            updateDashboardStats(data.dashboard);
            updateCategoryProgress(data.dashboard.category_progress);
            updateRecentRecords(data.dashboard.recent_records);
        } else {
            showNotification('ダッシュボードデータの読み込みに失敗しました', 'error');
        }
    } catch (error) {
        console.error('ダッシュボードデータの読み込みエラー:', error);
        showNotification('ダッシュボードデータの読み込みに失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// ダッシュボード統計の更新
function updateDashboardStats(dashboard) {
    document.getElementById('totalItems').textContent = dashboard.total_items || 0;
    document.getElementById('inventoriedItems').textContent = dashboard.inventoried_items || 0;
    document.getElementById('progressRate').textContent = `${dashboard.progress_rate || 0}%`;
    document.getElementById('totalAmount').textContent = `¥${(dashboard.total_amount || 0).toLocaleString()}`;
}

// カテゴリー別進捗の更新
function updateCategoryProgress(categoryProgress) {
    const container = document.getElementById('categoryProgress');
    if (!container) return;

    if (!categoryProgress || categoryProgress.length === 0) {
        container.innerHTML = '<p class="text-muted">データがありません</p>';
        return;
    }

    container.innerHTML = categoryProgress.map(category => `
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

// 最近の記録の更新
function updateRecentRecords(recentRecords) {
    const container = document.getElementById('recentRecords');
    if (!container) return;

    if (!recentRecords || recentRecords.length === 0) {
        container.innerHTML = '<p class="text-muted">記録がありません</p>';
        return;
    }

    container.innerHTML = recentRecords.map(record => `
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

// 集計サマリーの読み込み
async function loadSummaryData() {
    try {
        const response = await fetch(`${API_BASE}/reports/summary-by-date`);
        const data = await response.json();
        
        if (data.success) {
            updateSummarySection(data.summary);
            updateInventorySummaryTable(data.summary);
        }
    } catch (error) {
        console.error('集計サマリーの読み込みエラー:', error);
    }
}

// 集計サマリーの更新（通常表示用）
function updateSummarySection(summary) {
    const container = document.getElementById('summarySection');
    if (!container) return;

    let html = `
        <div class="summary-header">
            <h4>棚卸日: ${summary.formatted_date}</h4>
        </div>
    `;

    if (summary.category_summary && summary.category_summary.length > 0) {
        html += `
            <h5>カテゴリー別集計</h5>
            <table class="summary-table">
                <thead>
                    <tr>
                        <th>カテゴリー</th>
                        <th>品目数</th>
                        <th>総数量</th>
                        <th>総金額</th>
                    </tr>
                </thead>
                <tbody>
        `;
        
        summary.category_summary.forEach(category => {
            html += `
                <tr>
                    <td>${category.category}</td>
                    <td class="text-right">${category.item_count}</td>
                    <td class="text-right">${category.total_quantity}</td>
                    <td class="text-right">¥${category.total_amount.toLocaleString()}</td>
                </tr>
            `;
        });
        
        html += `
                </tbody>
            </table>
        `;
        
        // 総合計
        if (summary.grand_total) {
            html += `
                <div class="grand-total-summary">
                    <h5>総合計</h5>
                    <div class="total-stats">
                        <span>品目数: ${summary.grand_total.total_items}</span>
                        <span>総金額: ¥${summary.grand_total.total_amount.toLocaleString()}</span>
                    </div>
                </div>
            `;
        }
    } else {
        html += '<p class="text-muted">本日の棚卸記録はありません</p>';
    }

    container.innerHTML = html;
}

// 印刷用棚卸表の更新
function updateInventorySummaryTable(summary) {
    const today = new Date().toISOString().split('T')[0];
    
    // 印刷用日付の設定
    const printDateElement = document.getElementById('printInventoryDate');
    if (printDateElement) {
        const dateObj = new Date();
        const year = dateObj.getFullYear();
        const month = String(dateObj.getMonth() + 1).padStart(2, '0');
        const day = String(dateObj.getDate()).padStart(2, '0');
        printDateElement.textContent = `(令和${year - 2018}年${month}月${day}日)`;
    }
    
    // 本日の棚卸記録を取得して印刷用テーブルを生成
    fetch(`/api/inventory/records?start_date=${today}&end_date=${today}`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                generateInventorySummaryTable(data.records);
            }
        })
        .catch(error => {
            console.error('棚卸記録の取得に失敗しました:', error);
        });
}

// 印刷用棚卸表の生成
function generateInventorySummaryTable(records) {
    const tbody = document.getElementById('inventorySummaryBody');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    if (!records || records.length === 0) {
        const row = tbody.insertRow();
        const cell = row.insertCell();
        cell.colSpan = 3;
        cell.textContent = '本日の棚卸記録はありません';
        cell.style.textAlign = 'center';
        cell.style.padding = '20px';
        cell.style.color = '#666';
        return;
    }
    
    // カテゴリー別にグループ化
    const categoryGroups = {};
    let grandTotalQuantity = 0;
    let grandTotalAmount = 0;
    
    records.forEach(record => {
        const category = record.category || 'その他';
        if (!categoryGroups[category]) {
            categoryGroups[category] = {
                items: [],
                totalQuantity: 0,
                totalAmount: 0
            };
        }
        
        categoryGroups[category].items.push(record);
        categoryGroups[category].totalQuantity += parseFloat(record.quantity || 0);
        categoryGroups[category].totalAmount += parseFloat(record.total_amount || 0);
        
        grandTotalQuantity += parseFloat(record.quantity || 0);
        grandTotalAmount += parseFloat(record.total_amount || 0);
    });
    
    // カテゴリー別にテーブル行を生成
    Object.keys(categoryGroups).sort().forEach(category => {
        const group = categoryGroups[category];
        
        // 各品目を表示
        group.items.forEach(record => {
            const row = tbody.insertRow();
            row.innerHTML = `
                <td class="item-name">${record.item_name || record.item_code}</td>
                <td class="quantity">１式</td>
                <td class="amount">¥${parseInt(record.total_amount || 0).toLocaleString()}</td>
            `;
        });
        
        // カテゴリー小計行（複数カテゴリーがある場合のみ）
        if (Object.keys(categoryGroups).length > 1) {
            const subtotalRow = tbody.insertRow();
            subtotalRow.className = 'category-subtotal';
            subtotalRow.innerHTML = `
                <td class="item-name">合計 ${category}</td>
                <td class="quantity">１式</td>
                <td class="amount">¥${parseInt(group.totalAmount).toLocaleString()}</td>
            `;
        }
    });
    
    // 総合計行（複数カテゴリーがある場合のみ）
    if (Object.keys(categoryGroups).length > 1) {
        const grandTotalRow = tbody.insertRow();
        grandTotalRow.className = 'grand-total';
        grandTotalRow.innerHTML = `
            <td class="item-name">総合計 (税別)</td>
            <td class="quantity">１式</td>
            <td class="amount">¥${parseInt(grandTotalAmount).toLocaleString()}</td>
        `;
    }
}

// リアルタイム検索の処理
function handleRealtimeSearch(e) {
    const query = e.target.value.trim();
    
    // 前回のタイマーをクリア
    if (searchTimeout) {
        clearTimeout(searchTimeout);
    }
    
    // 300ms後に検索実行
    searchTimeout = setTimeout(() => {
        loadItems(1, query);
    }, 300);
}

// 検索キーダウンの処理
function handleSearchKeydown(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        const query = e.target.value.trim();
        loadItems(1, query);
    } else if (e.key === 'Escape') {
        clearSearch();
    }
}

// 検索クリア
function clearSearch() {
    const searchInput = document.getElementById('itemSearchInput');
    if (searchInput) {
        searchInput.value = '';
        loadItems();
    }
}

// カテゴリー一覧の読み込み
async function loadCategories() {
    try {
        const response = await fetch(`${API_BASE}/items/categories`);
        const data = await response.json();
        
        if (data.success) {
            updateCategorySelects(data.categories);
        }
    } catch (error) {
        console.error('カテゴリー読み込みエラー:', error);
    }
}

// カテゴリーセレクトボックスの更新
function updateCategorySelects(categories) {
    const selects = [
        'categoryFilter',
        'recordCategoryFilter', 
        'reportCategory',
        'category'
    ];
    
    selects.forEach(selectId => {
        const select = document.getElementById(selectId);
        if (select) {
            // 既存のオプションを保持（「すべてのカテゴリー」など）
            const defaultOptions = Array.from(select.options).filter(option => !option.value || option.value === '');
            
            // セレクトをクリア
            select.innerHTML = '';
            
            // デフォルトオプションを復元
            defaultOptions.forEach(option => {
                select.appendChild(option);
            });
            
            // カテゴリーオプションを追加
            categories.forEach(category => {
                const option = document.createElement('option');
                option.value = category;
                option.textContent = category;
                select.appendChild(option);
            });
        }
    });
}

// 単位一覧の読み込み
async function loadUnits() {
    try {
        const response = await fetch(`${API_BASE}/items/units`);
        const data = await response.json();
        
        if (data.success) {
            updateUnitSelect(data.units);
        }
    } catch (error) {
        console.error('単位読み込みエラー:', error);
    }
}

// 単位セレクトボックスの更新
function updateUnitSelect(units) {
    const select = document.getElementById('unit');
    if (select) {
        // 既存のデフォルトオプションを保持
        const defaultOption = select.querySelector('option[value=""]');
        select.innerHTML = '';
        
        if (defaultOption) {
            select.appendChild(defaultOption);
        }
        
        units.forEach(unit => {
            const option = document.createElement('option');
            option.value = unit;
            option.textContent = unit;
            select.appendChild(option);
        });
    }
}

// 品目一覧の読み込み
async function loadItems(page = 1, search = '') {
    try {
        showLoading();
        
        const categoryFilter = document.getElementById('categoryFilter');
        const category = categoryFilter ? categoryFilter.value : '';
        
        const params = new URLSearchParams({
            page: page,
            per_page: itemsPerPage,
            search: search,
            category: category
        });
        
        const response = await fetch(`${API_BASE}/items?${params}`);
        const data = await response.json();
        
        if (data.success) {
            updateItemsTable(data.items);
            updatePagination('itemsPagination', data.pagination, loadItems);
            currentPage = page;
        } else {
            showNotification('品目一覧の読み込みに失敗しました', 'error');
        }
    } catch (error) {
        console.error('品目読み込みエラー:', error);
        showNotification('品目一覧の読み込みに失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 品目テーブルの更新
function updateItemsTable(items) {
    const tbody = document.getElementById('itemsTableBody');
    if (!tbody) return;
    
    if (!items || items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="text-center text-muted">データがありません</td></tr>';
        return;
    }
    
    tbody.innerHTML = items.map(item => `
        <tr>
            <td>${item.item_code}</td>
            <td>${item.item_name}</td>
            <td>${item.unit}</td>
            <td class="text-right">¥${item.unit_price.toLocaleString()}</td>
            <td>${item.category}</td>
            <td>${item.manufacturer || ''}</td>
            <td>${item.supplier || ''}</td>
            <td class="no-print">
                <button class="btn btn-secondary btn-sm" onclick="editItem(${item.id})">編集</button>
                <button class="btn btn-danger btn-sm" onclick="deleteItem(${item.id})">削除</button>
            </td>
        </tr>
    `).join('');
}

// 品目コード入力（オートコンプリート）
async function handleItemCodeInput(e) {
    const query = e.target.value.trim();
    console.log('入力:', query); // 一時デバッグ用
    
    if (query.length < 1) {
        hideAutocomplete();
        clearItemFields();
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/items/search?q=${encodeURIComponent(query)}&limit=10`);
        const data = await response.json();
        
        console.log('API応答:', data); // 一時デバッグ用
        
        if (data.success) {
            console.log('アイテム数:', data.items.length); // 一時デバッグ用
            showAutocomplete(data.items);
        }
    } catch (error) {
        console.error('オートコンプリート検索エラー:', error);
    }
}

// オートコンプリート表示
function showAutocomplete(items) {
    const container = document.getElementById('autocompleteResults');
    if (!container) return;
    
    if (!items || items.length === 0) {
        hideAutocomplete();
        return;
    }
    
    container.innerHTML = items.map((item, index) => `
        <div class="autocomplete-item" data-index="${index}" onclick="selectAutocompleteItem(${index})">
            <div><strong>${item.item_code}</strong> - ${item.item_name}</div>
            <div style="font-size: 0.8em; color: #666;">
                ${item.unit} | ¥${item.unit_price.toLocaleString()} | ${item.category}
            </div>
        </div>
    `).join('');
    
    container.classList.add('show');
    
    // アイテムデータを保存
    container._items = items;
}

// オートコンプリート非表示
function hideAutocomplete() {
    const container = document.getElementById('autocompleteResults');
    if (container) {
        container.classList.remove('show');
        setTimeout(() => {
            container.innerHTML = '';
        }, 200);
    }
}

// オートコンプリートアイテム選択
function selectAutocompleteItem(index) {
    const container = document.getElementById('autocompleteResults');
    if (!container || !container._items) return;
    
    const item = container._items[index];
    if (item) {
        selectedItem = item;
        
        // フィールドに値を設定
        document.getElementById('itemCodeInput').value = item.item_code;
        document.getElementById('itemNameDisplay').value = item.item_name;
        document.getElementById('unitDisplay').value = item.unit;
        
        // 金額計算
        calculateAmount();
        
        hideAutocomplete();
        
        // 数量入力にフォーカス
        const quantityInput = document.getElementById('quantityInput');
        if (quantityInput) {
            quantityInput.focus();
        }
    }
}

// 品目コード入力のキーダウン処理
function handleItemCodeKeydown(e) {
    const container = document.getElementById('autocompleteResults');
    
    // オートコンプリートが表示されている場合の処理
    if (container && container.classList.contains('show')) {
        const items = container.querySelectorAll('.autocomplete-item');
        let selectedIndex = Array.from(items).findIndex(item => item.classList.contains('selected'));
        
        switch (e.key) {
            case 'ArrowDown':
                e.preventDefault();
                selectedIndex = selectedIndex < 0 ? 0 : Math.min(selectedIndex + 1, items.length - 1);
                updateAutocompleteSelection(items, selectedIndex);
                break;
            case 'ArrowUp':
                e.preventDefault();
                selectedIndex = selectedIndex < 0 ? items.length - 1 : Math.max(selectedIndex - 1, 0);
                updateAutocompleteSelection(items, selectedIndex);
                break;
            case 'Enter':
                e.preventDefault();
                if (selectedIndex >= 0) {
                    selectAutocompleteItem(selectedIndex);
                } else if (items.length > 0) {
                    selectAutocompleteItem(0); // 最初のアイテムを選択
                }
                break;
            case 'Escape':
                hideAutocomplete();
                break;
        }
    } else {
        // オートコンプリートが表示されていない場合
        if (e.key === 'Enter') {
            e.preventDefault();
            const query = e.target.value.trim();
            if (query) {
                // 完全一致検索を試行
                searchExactMatch(query);
            }
        }
    }
}

// 数量入力のキーダウン処理
function handleQuantityKeydown(e) {
    if (e.key === 'Enter') {
        e.preventDefault();
        // フォーム送信
        const form = document.getElementById('inventoryForm');
        if (form && selectedItem) {
            const submitEvent = new Event('submit', { bubbles: true, cancelable: true });
            form.dispatchEvent(submitEvent);
        }
    }
}

// 完全一致検索（バーコードリーダー対応）
async function searchExactMatch(query) {
    try {
        const response = await fetch(`${API_BASE}/items/search?q=${encodeURIComponent(query)}&limit=1`);
        const data = await response.json();
        
        if (data.success && data.items && data.items.length > 0) {
            const item = data.items[0];
            // 完全一致または前方一致の場合、自動選択
            if (item.item_code === query || item.item_code.startsWith(query)) {
                selectedItem = item;
                
                // フィールドに値を設定
                document.getElementById('itemCodeInput').value = item.item_code;
                document.getElementById('itemNameDisplay').value = item.item_name;
                document.getElementById('unitDisplay').value = item.unit;
                
                // 金額計算
                calculateAmount();
                
                // 数量入力にフォーカス
                const quantityInput = document.getElementById('quantityInput');
                if (quantityInput) {
                    quantityInput.focus();
                    quantityInput.select(); // 既存値があれば選択状態にする
                }
                
                hideAutocomplete();
            } else {
                // 部分一致のみの場合、オートコンプリートを表示
                showAutocomplete(data.items);
            }
        } else {
            showNotification('該当する品目が見つかりません', 'warning');
        }
    } catch (error) {
        console.error('完全一致検索エラー:', error);
    }
}

// オートコンプリート選択状態の更新
function updateAutocompleteSelection(items, selectedIndex) {
    items.forEach((item, index) => {
        if (index === selectedIndex) {
            item.classList.add('selected');
        } else {
            item.classList.remove('selected');
        }
    });
}

// 品目フィールドのクリア
function clearItemFields() {
    selectedItem = null;
    document.getElementById('itemNameDisplay').value = '';
    document.getElementById('unitDisplay').value = '';
    document.getElementById('amountDisplay').value = '';
}

// 金額計算
function calculateAmount() {
    const quantityInput = document.getElementById('quantityInput');
    const amountDisplay = document.getElementById('amountDisplay');
    
    if (!quantityInput || !amountDisplay || !selectedItem) return;
    
    const quantity = parseFloat(quantityInput.value) || 0;
    const unitPrice = selectedItem.unit_price || 0;
    const amount = quantity * unitPrice;
    
    amountDisplay.value = `¥${amount.toLocaleString()}`;
}

// 棚卸フォームのクリア
function clearInventoryForm() {
    document.getElementById('inventoryForm').reset();
    clearItemFields();
    setDefaultInventoryDate();
    
    // 品目コード入力欄にフォーカス（バーコードリーダー対応）
    const itemCodeInput = document.getElementById('itemCodeInput');
    if (itemCodeInput) {
        setTimeout(() => {
            itemCodeInput.focus();
        }, 100);
    }
}

// デフォルト棚卸日の設定
function setDefaultInventoryDate() {
    const dateInput = document.getElementById('inventoryDate');
    if (dateInput && !dateInput.value) {
        const today = new Date();
        dateInput.value = today.toISOString().split('T')[0];
    }
}

// 棚卸記録の送信処理
async function handleInventorySubmit(e) {
    e.preventDefault();
    
    if (!selectedItem) {
        showNotification('品目を選択してください', 'warning');
        return;
    }
    
    const formData = new FormData(e.target);
    const data = {
        inventory_date: formData.get('inventoryDate'),
        item_code: selectedItem.item_code,
        quantity: parseFloat(formData.get('quantity')),
        unit_price: selectedItem.unit_price
    };
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/inventory/records`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('棚卸記録を保存しました', 'success');
            clearInventoryForm();
            loadInventoryRecords();
            loadDashboardData();
            loadSummaryData();
            
            // 品目コード入力欄にフォーカス（バーコードリーダー対応）
            setTimeout(() => {
                const itemCodeInput = document.getElementById('itemCodeInput');
                if (itemCodeInput) {
                    itemCodeInput.focus();
                }
            }, 200);
        } else {
            showNotification(result.message || '保存に失敗しました', 'error');
        }
    } catch (error) {
        console.error('棚卸記録保存エラー:', error);
        showNotification('保存に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 棚卸記録一覧の読み込み
async function loadInventoryRecords(page = 1) {
    try {
        showLoading();
        
        const startDate = document.getElementById('startDateFilter')?.value || '';
        const endDate = document.getElementById('endDateFilter')?.value || '';
        const category = document.getElementById('recordCategoryFilter')?.value || '';
        
        const params = new URLSearchParams({
            page: page,
            per_page: itemsPerPage,
            start_date: startDate,
            end_date: endDate,
            category: category
        });
        
        const response = await fetch(`${API_BASE}/inventory/records?${params}`);
        const data = await response.json();
        
        if (data.success) {
            updateRecordsTable(data.records);
            updatePagination('recordsPagination', data.pagination, loadInventoryRecords);
        } else {
            showNotification('棚卸記録の読み込みに失敗しました', 'error');
        }
    } catch (error) {
        console.error('棚卸記録読み込みエラー:', error);
        showNotification('棚卸記録の読み込みに失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 棚卸記録テーブルの更新
function updateRecordsTable(records) {
    const tbody = document.getElementById('recordsTableBody');
    if (!tbody) return;
    
    if (!records || records.length === 0) {
        tbody.innerHTML = '<tr><td colspan="10" class="text-center text-muted">データがありません</td></tr>';
        return;
    }
    
    tbody.innerHTML = records.map((record, index) => `
        <tr>
            <td>${index + 1}</td>
            <td>${record.inventory_date}</td>
            <td>${record.item_code}</td>
            <td>${record.item_name || ''}</td>
            <td class="text-right">${record.quantity}</td>
            <td>${record.unit || ''}</td>
            <td class="text-right">¥${(record.unit_price || 0).toLocaleString()}</td>
            <td class="text-right">¥${(record.total_amount || 0).toLocaleString()}</td>
            <td>${record.category || ''}</td>
            <td class="no-print">
                <button class="btn btn-secondary btn-sm" onclick="editInventoryRecord(${record.id})">編集</button>
                <button class="btn btn-danger btn-sm" onclick="deleteRecord(${record.id})">削除</button>
            </td>
        </tr>
    `).join('');
}

// ページネーションの更新
function updatePagination(containerId, pagination, loadFunction) {
    const container = document.getElementById(containerId);
    if (!container) return;
    
    if (!pagination || pagination.pages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    const functionName = loadFunction.name || 'loadItems';
    let html = '';
    
    // 前へボタン
    html += `<button ${!pagination.has_prev ? 'disabled' : ''} onclick="${functionName}(${pagination.page - 1})">前へ</button>`;
    
    // ページ番号
    const startPage = Math.max(1, pagination.page - 2);
    const endPage = Math.min(pagination.pages, pagination.page + 2);
    
    for (let i = startPage; i <= endPage; i++) {
        html += `<button class="${i === pagination.page ? 'active' : ''}" onclick="${functionName}(${i})">${i}</button>`;
    }
    
    // 次へボタン
    html += `<button ${!pagination.has_next ? 'disabled' : ''} onclick="${functionName}(${pagination.page + 1})">次へ</button>`;
    
    container.innerHTML = html;
}

// レポート関連の処理
function setDefaultReportDates() {
    const startDate = document.getElementById('reportStartDate');
    const endDate = document.getElementById('reportEndDate');
    
    if (startDate && endDate) {
        const today = new Date();
        const todayStr = today.toISOString().split('T')[0];
        
        if (!startDate.value) startDate.value = todayStr;
        if (!endDate.value) endDate.value = todayStr;
    }
}

// レポート生成処理
async function handleReportSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const data = {
        start_date: formData.get('startDate'),
        end_date: formData.get('endDate'),
        category: formData.get('category'),
        report_type: formData.get('reportType')
    };
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/reports/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            displayReportResults(result.report);
        } else {
            showNotification(result.message || 'レポート生成に失敗しました', 'error');
        }
    } catch (error) {
        console.error('レポート生成エラー:', error);
        showNotification('レポート生成に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// レポート結果の表示
function displayReportResults(report) {
    const container = document.getElementById('reportContent');
    if (!container) return;
    
    let html = `
        <div class="report-header">
            <h4>${report.report_type === 'category' ? 'カテゴリー別' : '品目別'}レポート</h4>
            <p>期間: ${report.period.formatted_period}</p>
            <p>フィルター: ${report.filter.category}</p>
        </div>
    `;
    
    if (report.report_type === 'category') {
        html += generateCategoryReportTable(report);
    } else {
        html += generateItemReportTable(report);
    }
    
    container.innerHTML = html;
}

// カテゴリー別レポートテーブル生成
function generateCategoryReportTable(report) {
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>カテゴリー</th>
                    <th>品目数</th>
                    <th>総数量</th>
                    <th>総金額</th>
                    <th>平均単価</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    report.categories.forEach(category => {
        html += `
            <tr>
                <td>${category.category}</td>
                <td class="text-right">${category.item_count}</td>
                <td class="text-right">${category.total_quantity.toLocaleString()}</td>
                <td class="text-right">¥${category.total_amount.toLocaleString()}</td>
                <td class="text-right">¥${category.avg_unit_price.toLocaleString()}</td>
            </tr>
        `;
    });
    
    html += `
                <tr class="total-row">
                    <td><strong>合計</strong></td>
                    <td class="text-right"><strong>${report.summary.total_items}</strong></td>
                    <td class="text-right"><strong>${report.summary.total_quantity.toLocaleString()}</strong></td>
                    <td class="text-right"><strong>¥${report.summary.total_amount.toLocaleString()}</strong></td>
                    <td class="text-right">-</td>
                </tr>
            </tbody>
        </table>
    `;
    
    return html;
}

// 品目別レポートテーブル生成
function generateItemReportTable(report) {
    let html = `
        <table class="data-table">
            <thead>
                <tr>
                    <th>品目コード</th>
                    <th>品目名</th>
                    <th>カテゴリー</th>
                    <th>総数量</th>
                    <th>単位</th>
                    <th>平均単価</th>
                    <th>総金額</th>
                </tr>
            </thead>
            <tbody>
    `;
    
    report.items.forEach(item => {
        html += `
            <tr>
                <td>${item.item_code}</td>
                <td>${item.item_name}</td>
                <td>${item.category}</td>
                <td class="text-right">${item.total_quantity.toLocaleString()}</td>
                <td>${item.unit}</td>
                <td class="text-right">¥${item.avg_unit_price.toLocaleString()}</td>
                <td class="text-right">¥${item.total_amount.toLocaleString()}</td>
            </tr>
        `;
    });
    
    html += `
                <tr class="total-row">
                    <td colspan="3"><strong>合計</strong></td>
                    <td class="text-right"><strong>${report.summary.total_quantity.toLocaleString()}</strong></td>
                    <td>-</td>
                    <td>-</td>
                    <td class="text-right"><strong>¥${report.summary.total_amount.toLocaleString()}</strong></td>
                </tr>
            </tbody>
        </table>
    `;
    
    return html;
}

// CSV出力
async function exportToCsv() {
    const reportForm = document.getElementById('reportForm');
    if (!reportForm) return;
    
    const formData = new FormData(reportForm);
    const data = {
        start_date: formData.get('startDate'),
        end_date: formData.get('endDate'),
        category: formData.get('category'),
        report_type: formData.get('reportType')
    };
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/reports/export/csv`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `inventory_report_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            showNotification('CSVファイルをダウンロードしました', 'success');
        } else {
            showNotification('CSV出力に失敗しました', 'error');
        }
    } catch (error) {
        console.error('CSV出力エラー:', error);
        showNotification('CSV出力に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 印刷
function printReport() {
    // 印刷用のスタイルを適用
    document.body.classList.add('print-preview');
    
    // 印刷実行
    window.print();
    
    // 印刷後にスタイルを元に戻す
    setTimeout(() => {
        document.body.classList.remove('print-preview');
    }, 1000);
}

// モーダル関連の処理
function setupModalEvents() {
    // モーダルクローズ
    document.querySelectorAll('.modal-close, .modal-cancel').forEach(btn => {
        btn.addEventListener('click', closeModal);
    });
    
    // モーダル背景クリック
    document.querySelectorAll('.modal').forEach(modal => {
        modal.addEventListener('click', (e) => {
            if (e.target === modal) {
                closeModal();
            }
        });
    });
}

// 品目モーダルを開く
function openItemModal(itemId = null) {
    const modal = document.getElementById('itemModal');
    const title = document.getElementById('itemModalTitle');
    const form = document.getElementById('itemForm');
    
    if (!modal || !title || !form) return;
    
    if (itemId) {
        title.textContent = '品目を編集';
        loadItemForEdit(itemId);
    } else {
        title.textContent = '品目を追加';
        form.reset();
        document.getElementById('itemId').value = '';
    }
    
    modal.classList.add('show');
}

// モーダルを閉じる
function closeModal() {
    document.querySelectorAll('.modal').forEach(modal => {
        modal.classList.remove('show');
    });
}

// 品目フォーム送信処理
async function handleItemSubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const itemId = formData.get('itemId');
    const data = {
        item_code: formData.get('itemCode'),
        item_name: formData.get('itemName'),
        unit: formData.get('unit'),
        unit_price: parseFloat(formData.get('unitPrice')),
        category: formData.get('category'),
        manufacturer: formData.get('manufacturer'),
        supplier: formData.get('supplier')
    };
    
    try {
        showLoading();
        
        const url = itemId ? `${API_BASE}/items/${itemId}` : `${API_BASE}/items`;
        const method = itemId ? 'PUT' : 'POST';
        
        const response = await fetch(url, {
            method: method,
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification(itemId ? '品目を更新しました' : '品目を追加しました', 'success');
            closeModal();
            loadItems();
            loadCategories();
            loadUnits();
        } else {
            showNotification(result.message || '保存に失敗しました', 'error');
        }
    } catch (error) {
        console.error('品目保存エラー:', error);
        showNotification('保存に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 品目コード自動生成
async function generateItemCode() {
    const categorySelect = document.getElementById('category');
    const category = categorySelect ? categorySelect.value : '';
    
    try {
        const response = await fetch(`${API_BASE}/items/generate-code`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ category: category })
        });
        
        const result = await response.json();
        
        if (result.success) {
            const itemCodeInput = document.getElementById('itemCode');
            if (itemCodeInput) {
                itemCodeInput.value = result.item_code;
            }
        } else {
            showNotification('品目コードの生成に失敗しました', 'error');
        }
    } catch (error) {
        console.error('品目コード生成エラー:', error);
        showNotification('品目コードの生成に失敗しました', 'error');
    }
}

// 編集用品目データの読み込み
async function loadItemForEdit(itemId) {
    try {
        const response = await fetch(`${API_BASE}/items/${itemId}`);
        const result = await response.json();
        
        if (result.success) {
            const item = result.item;
            document.getElementById('itemId').value = item.id;
            document.getElementById('itemCode').value = item.item_code;
            document.getElementById('itemName').value = item.item_name;
            document.getElementById('unit').value = item.unit;
            document.getElementById('unitPrice').value = item.unit_price;
            document.getElementById('category').value = item.category;
            document.getElementById('manufacturer').value = item.manufacturer || '';
            document.getElementById('supplier').value = item.supplier || '';
        }
    } catch (error) {
        console.error('品目データ読み込みエラー:', error);
        showNotification('品目データの読み込みに失敗しました', 'error');
    }
}

// 品目編集
function editItem(itemId) {
    openItemModal(itemId);
}

// 品目削除
async function deleteItem(itemId) {
    if (!confirm('この品目を削除しますか？')) return;
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/items/${itemId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('品目を削除しました', 'success');
            loadItems();
        } else {
            showNotification(result.message || '削除に失敗しました', 'error');
        }
    } catch (error) {
        console.error('品目削除エラー:', error);
        showNotification('削除に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 棚卸記録編集
function editInventoryRecord(recordId) {
    const newQuantity = prompt('新しい数量を入力してください:');
    
    if (newQuantity === null) return; // キャンセル
    
    const quantity = parseFloat(newQuantity);
    if (isNaN(quantity) || quantity < 0) {
        showNotification('正しい数量を入力してください', 'error');
        return;
    }
    
    updateInventoryRecord(recordId, quantity);
}

// 棚卸記録更新
async function updateInventoryRecord(recordId, quantity) {
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/inventory/records/${recordId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                quantity: quantity
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('棚卸記録を更新しました', 'success');
            loadInventoryRecords();
            loadDashboardData();
            loadSummaryData();
        } else {
            showNotification(result.message || '更新に失敗しました', 'error');
        }
    } catch (error) {
        console.error('記録更新エラー:', error);
        showNotification('更新に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 棚卸記録削除
async function deleteRecord(recordId) {
    if (!confirm('この棚卸記録を削除しますか？')) return;
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/inventory/records/${recordId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('棚卸記録を削除しました', 'success');
            loadInventoryRecords();
            loadDashboardData();
            loadSummaryData();
        } else {
            showNotification(result.message || '削除に失敗しました', 'error');
        }
    } catch (error) {
        console.error('記録削除エラー:', error);
        showNotification('削除に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// ローディング表示
function showLoading() {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.add('show');
    }
}

// ローディング非表示
function hideLoading() {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.remove('show');
    }
}

// 通知表示
function showNotification(message, type = 'info') {
    const notification = document.getElementById('notification');
    const messageElement = notification.querySelector('.notification-message');
    
    if (!notification || !messageElement) return;
    
    // 既存の通知を非表示
    notification.classList.remove('show', 'success', 'error', 'warning', 'info');
    
    // 新しい通知を設定
    messageElement.textContent = message;
    notification.classList.add('show', type);
    
    // 自動非表示（5秒後）
    setTimeout(() => {
        notification.classList.remove('show');
    }, 5000);
    
    // クローズボタンのイベント
    const closeBtn = notification.querySelector('.notification-close');
    if (closeBtn) {
        closeBtn.onclick = () => {
            notification.classList.remove('show');
        };
    }
}



// カテゴリー使用状況の読み込み（カテゴリー管理セクション用）
function loadCategoriesUsage() {
    fetch(`${API_BASE}/items/categories/usage`)
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                updateCategoriesTable(data.categories);
            } else {
                showNotification('カテゴリー一覧の取得に失敗しました', 'error');
            }
        })
        .catch(error => {
            console.error('カテゴリー読み込みエラー:', error);
            showNotification('カテゴリー一覧の取得に失敗しました', 'error');
        });
}

// カテゴリーテーブルの更新
function updateCategoriesTable(categories) {
    const tbody = document.getElementById('categoriesTableBody');
    if (!tbody) return;
    
    if (!categories || categories.length === 0) {
        tbody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">カテゴリーがありません</td></tr>';
        return;
    }
    
    tbody.innerHTML = categories.map(category => `
        <tr>
            <td>${category.category}</td>
            <td class="text-right">${category.item_count}品目</td>
            <td class="no-print">
                <button class="btn btn-sm btn-secondary" onclick="editCategory('${category.category}')">
                    ✏️ 編集
                </button>
                <button class="btn btn-sm btn-danger" onclick="deleteCategory('${category.category}')">
                    🗑️ 削除
                </button>
            </td>
        </tr>
    `).join('');
}

// カテゴリー追加フォームの処理
async function handleCategorySubmit(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const categoryName = formData.get('categoryName').trim();
    
    if (!categoryName) {
        showNotification('カテゴリー名を入力してください', 'error');
        return;
    }
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/items/categories`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                category_name: categoryName
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('カテゴリーが追加されました', 'success');
            e.target.reset();
            loadCategoriesUsage();
            loadCategories(); // カテゴリーフィルターも更新
        } else {
            showNotification(result.message || 'カテゴリーの追加に失敗しました', 'error');
        }
    } catch (error) {
        console.error('カテゴリー追加エラー:', error);
        showNotification('カテゴリーの追加に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// カテゴリー編集
function editCategory(categoryName) {
    const newName = prompt(`カテゴリー名を変更してください:`, categoryName);
    
    if (newName === null || newName.trim() === '') {
        return;
    }
    
    if (newName.trim() === categoryName) {
        showNotification('同じカテゴリー名です', 'warning');
        return;
    }
    
    updateCategoryName(categoryName, newName.trim());
}

// カテゴリー名変更
async function updateCategoryName(oldName, newName) {
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/items/categories/${encodeURIComponent(oldName)}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                new_name: newName
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification(result.message, 'success');
            loadCategoriesUsage();
            loadCategories(); // カテゴリーフィルターも更新
            loadItems(); // 品目一覧も更新
        } else {
            showNotification(result.message || 'カテゴリー名の変更に失敗しました', 'error');
        }
    } catch (error) {
        console.error('カテゴリー名変更エラー:', error);
        showNotification('カテゴリー名の変更に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// カテゴリー削除
async function deleteCategory(categoryName) {
    if (!confirm(`カテゴリー「${categoryName}」を削除しますか？\n\n注意: このカテゴリーを使用している品目がある場合は削除できません。`)) {
        return;
    }
    
    try {
        showLoading();
        
        const response = await fetch(`${API_BASE}/items/categories/${encodeURIComponent(categoryName)}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (result.success) {
            showNotification('カテゴリーが削除されました', 'success');
            loadCategoriesUsage();
            loadCategories(); // カテゴリーフィルターも更新
        } else {
            showNotification(result.message || 'カテゴリーの削除に失敗しました', 'error');
        }
    } catch (error) {
        console.error('カテゴリー削除エラー:', error);
        showNotification('カテゴリーの削除に失敗しました', 'error');
    } finally {
        hideLoading();
    }
}

// 数量調整機能
async function handleQuantityAdjustment(button, direction) {
    const row = button.closest('tr');
    const itemId = row.dataset.itemId;
    const currentQtyElement = row.querySelector('.current-quantity');
    const currentQty = parseFloat(currentQtyElement.textContent) || 0;
    
    const adjustment = direction;
    const newQty = Math.max(0, currentQty + adjustment);
    
    try {
        const response = await fetch(`${API_BASE}/items/${itemId}/adjust-quantity`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                adjustment: adjustment
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            currentQtyElement.textContent = newQty;
            updateAlertStatus(row, result.data.is_alert_needed);
            showNotification(`数量を${adjustment > 0 ? '増加' : '減少'}しました`, 'success');
            loadDashboardData(); // 統計を更新
        } else {
            showNotification(result.message || '数量調整に失敗しました', 'error');
        }
    } catch (error) {
        console.error('数量調整エラー:', error);
        showNotification('数量調整に失敗しました', 'error');
    }
}

// アラート状態更新
function updateAlertStatus(row, isAlert) {
    const statusElement = row.querySelector('.status-badge');
    if (isAlert) {
        statusElement.className = 'status-badge status-low';
        statusElement.textContent = '在庫不足';
    } else {
        statusElement.className = 'status-badge status-normal';
        statusElement.textContent = '正常';
    }
}

// アラート編集モード切り替え
function toggleAlertEdit(button) {
    const alertItem = button.closest('.alert-item');
    const displayElement = alertItem.querySelector('.alert-item-details');
    const editElement = alertItem.querySelector('.inline-edit');
    const input = editElement.querySelector('input');
    
    const currentValue = displayElement.textContent.match(/(\d+\.?\d*)/);
    input.value = currentValue ? currentValue[1] : '';
    
    displayElement.style.display = 'none';
    editElement.classList.add('active');
    input.focus();
}

// アラート数量保存
async function saveAlertQuantity(button) {
    const alertItem = button.closest('.alert-item');
    const input = alertItem.querySelector('.inline-edit input');
    const newValue = parseFloat(input.value);
    const itemId = alertItem.dataset.itemId;
    
    if (isNaN(newValue) || newValue < 0) {
        showNotification('有効な数値を入力してください', 'error');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE}/items/${itemId}/alert-quantity`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                alert_quantity: newValue
            })
        });
        
        const result = await response.json();
        
        if (result.success) {
            cancelAlertEdit(button);
            loadAlerts(); // アラート一覧を再読み込み
            showNotification('アラート数量を更新しました', 'success');
        } else {
            showNotification(result.message || 'アラート数量の更新に失敗しました', 'error');
        }
    } catch (error) {
        console.error('アラート数量更新エラー:', error);
        showNotification('アラート数量の更新に失敗しました', 'error');
    }
}

// アラート編集キャンセル
function cancelAlertEdit(button) {
    const alertItem = button.closest('.alert-item');
    const displayElement = alertItem.querySelector('.alert-item-details');
    const editElement = alertItem.querySelector('.inline-edit');
    
    displayElement.style.display = 'block';
    editElement.classList.remove('active');
}

// アラート一覧読み込み
async function loadAlerts() {
    try {
        const response = await fetch(`${API_BASE}/items/alerts`);
        const result = await response.json();
        
        if (result.success) {
            displayAlerts(result.data);
        } else {
            console.error('アラート読み込みエラー:', result.message);
        }
    } catch (error) {
        console.error('アラート読み込みエラー:', error);
    }
}

// アラート表示
function displayAlerts(alerts) {
    const alertsContainer = document.getElementById('alertsContainer');
    if (!alertsContainer) return;
    
    if (alerts.length === 0) {
        alertsContainer.innerHTML = '<p>現在アラートはありません</p>';
        return;
    }
    
    const alertsHtml = alerts.map(alert => `
        <div class="alert-item ${alert.current_quantity === 0 ? 'critical' : ''}" data-item-id="${alert.id}">
            <div class="alert-item-info">
                <div class="alert-item-name">${alert.item_name}</div>
                <div class="alert-item-details">現在: ${alert.current_quantity}${alert.unit} / アラート: ${alert.alert_quantity}${alert.unit}</div>
                <div class="inline-edit">
                    <span>アラート数量:</span>
                    <input type="number" step="0.1" min="0">
                    <button type="button" class="inline-edit-btn inline-edit-save">保存</button>
                    <button type="button" class="inline-edit-btn inline-edit-cancel">キャンセル</button>
                </div>
            </div>
            <div class="alert-item-actions">
                <button type="button" class="edit-alert-btn">編集</button>
            </div>
        </div>
    `).join('');
    
    alertsContainer.innerHTML = alertsHtml;
}

