// modules/categories.js
import { client } from '../core/api-client.js';
import { showNotification } from '../core/notification.js';

// DOM Elements
const categoriesTableBody = document.getElementById('categoriesTableBody');
const categoryForm = document.getElementById('categoryForm');

async function loadCategoriesUsage() {
    // 全カテゴリーとその使用状況を両方取得
    const [allCategoriesResult, usageResult] = await Promise.all([
        client.get('/items/categories'),
        client.get('/items/categories/usage')
    ]);
    
    if (allCategoriesResult.success) {
        // 使用状況データをマップに変換
        const usageMap = new Map();
        if (usageResult.success && usageResult.usage) {
            usageResult.usage.forEach(item => {
                usageMap.set(item.category, item.item_count);
            });
        }
        
        // 全カテゴリーに使用状況を追加
        const categoriesWithUsage = allCategoriesResult.categories.map(category => ({
            category: category,
            item_count: usageMap.get(category) || 0
        }));
        
        updateCategoriesTable(categoriesWithUsage);
    }
}

function updateCategoriesTable(categories) {
    if (!categories || categories.length === 0) {
        categoriesTableBody.innerHTML = '<tr><td colspan="3" class="text-center text-muted">カテゴリーがありません</td></tr>';
        return;
    }
    categoriesTableBody.innerHTML = categories.map(cat => `
        <tr>
            <td>${cat.category}</td>
            <td class="text-right">${cat.item_count > 0 ? cat.item_count + '品目' : '<span class="text-muted">未使用</span>'}</td>
            <td class="no-print">
                <button class="btn btn-sm btn-secondary btn-edit-cat" data-name="${cat.category}">✏️ 編集</button>
                <button class="btn btn-sm btn-danger btn-delete-cat" data-name="${cat.category}"${cat.item_count > 0 ? ' disabled title="品目が登録されているため削除できません"' : ''}>🗑️ 削除</button>
            </td>
        </tr>
    `).join('');
}

async function handleCategorySubmit(e) {
    e.preventDefault();
    const categoryName = new FormData(categoryForm).get('categoryName').trim();
    if (!categoryName) {
        showNotification('カテゴリー名を入力してください', 'error');
        return;
    }
    const result = await client.post('/items/categories', { category_name: categoryName });
    if (result.success) {
        showNotification('カテゴリーが追加されました', 'success');
        categoryForm.reset();
        loadCategoriesUsage();
    }
}

async function editCategory(oldName) {
    const newName = prompt('新しいカテゴリー名を入力してください:', oldName);
    if (!newName || newName.trim() === '' || newName.trim() === oldName) {
        return;
    }
    const result = await client.put(`/items/categories/${encodeURIComponent(oldName)}`, { new_name: newName.trim() });
    if (result.success) {
        showNotification('カテゴリー名を変更しました', 'success');
        loadCategoriesUsage();
    }
}

async function deleteCategory(name) {
    if (!confirm(`カテゴリー「${name}」を削除しますか？\nこのカテゴリーを使用している品目がある場合は削除できません。`)) {
        return;
    }
    const result = await client.delete(`/items/categories/${encodeURIComponent(name)}`);
    if (result.success) {
        showNotification('カテゴリーを削除しました', 'success');
        loadCategoriesUsage();
    }
}

export function initCategoriesModule() {
    loadCategoriesUsage();
    categoryForm.addEventListener('submit', handleCategorySubmit);
    categoriesTableBody.addEventListener('click', (e) => {
        const target = e.target;
        if (target.classList.contains('btn-edit-cat')) {
            editCategory(target.dataset.name);
        }
        if (target.classList.contains('btn-delete-cat')) {
            deleteCategory(target.dataset.name);
        }
    });
}
