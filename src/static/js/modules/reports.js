// modules/reports.js
import { client } from '../core/api-client.js';
import { showNotification } from '../core/notification.js';

// DOM Elements
const reportForm = document.getElementById('reportForm');
const reportContent = document.getElementById('reportContent');

async function handleReportSubmit(e) {
    e.preventDefault();
    const formData = new FormData(reportForm);
    const data = {
        start_date: formData.get('startDate'),
        end_date: formData.get('endDate'),
        category: formData.get('category'),
        report_type: formData.get('reportType')
    };

    const result = await client.post('/reports/generate', data);
    if (result.success) {
        displayReportResults(result.report);
    }
}

function displayReportResults(report) {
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
    reportContent.innerHTML = html;
}

function generateCategoryReportTable(report) {
    let table = `
        <table class="data-table">
            <thead><tr><th>カテゴリー</th><th>品目数</th><th>総数量</th><th>総金額</th><th>平均単価</th></tr></thead>
            <tbody>`;
    report.categories.forEach(cat => {
        table += `<tr>
            <td>${cat.category}</td>
            <td class="text-right">${cat.item_count}</td>
            <td class="text-right">${cat.total_quantity.toLocaleString()}</td>
            <td class="text-right">¥${cat.total_amount.toLocaleString()}</td>
            <td class="text-right">¥${cat.avg_unit_price.toLocaleString()}</td>
        </tr>`;
    });
    table += `
            <tr class="total-row">
                <td><strong>合計</strong></td>
                <td class="text-right"><strong>${report.summary.total_items}</strong></td>
                <td class="text-right"><strong>${report.summary.total_quantity.toLocaleString()}</strong></td>
                <td class="text-right"><strong>¥${report.summary.total_amount.toLocaleString()}</strong></td>
                <td>-</td>
            </tr>
        </tbody></table>`;
    return table;
}

function generateItemReportTable(report) {
    let table = `
        <table class="data-table">
            <thead><tr><th>品目コード</th><th>品目名</th><th>カテゴリー</th><th>総数量</th><th>単位</th><th>平均単価</th><th>総金額</th></tr></thead>
            <tbody>`;
    report.items.forEach(item => {
        table += `<tr>
            <td>${item.item_code}</td>
            <td>${item.item_name}</td>
            <td>${item.category}</td>
            <td class="text-right">${item.total_quantity.toLocaleString()}</td>
            <td>${item.unit}</td>
            <td class="text-right">¥${item.avg_unit_price.toLocaleString()}</td>
            <td class="text-right">¥${item.total_amount.toLocaleString()}</td>
        </tr>`;
    });
    table += `
            <tr class="total-row">
                <td colspan="3"><strong>合計</strong></td>
                <td class="text-right"><strong>${report.summary.total_quantity.toLocaleString()}</strong></td>
                <td colspan="2">-</td>
                <td class="text-right"><strong>¥${report.summary.total_amount.toLocaleString()}</strong></td>
            </tr>
        </tbody></table>`;
    return table;
}

async function exportToCsv() {
    const formData = new FormData(reportForm);
    const data = {
        start_date: formData.get('startDate'),
        end_date: formData.get('endDate'),
        category: formData.get('category'),
        report_type: formData.get('reportType')
    };
    // This should ideally use the client, but handling blob responses requires a modification to the client.
    // For now, using fetch directly for simplicity.
    try {
        const response = await fetch('/api/reports/export/csv', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `report_${new Date().toISOString().slice(0,10)}.csv`;
            document.body.appendChild(a);
            a.click();
            a.remove();
            window.URL.revokeObjectURL(url);
            showNotification('CSVをダウンロードしました', 'success');
        } else {
            showNotification('CSVのエクスポートに失敗しました', 'error');
        }
    } catch (error) {
        showNotification('CSVのエクスポート中にエラーが発生しました', 'error');
    }
}

function printReport() {
    window.print();
}

async function loadCategoriesForReport() {
    try {
        const result = await client.get('/items/categories');
        if (result.success) {
            const reportCategorySelect = document.getElementById('reportCategory');
            if (reportCategorySelect) {
                // Clear existing options except the first one
                reportCategorySelect.innerHTML = '<option value="">すべてのカテゴリー</option>';

                // Add categories
                result.categories.forEach(category => {
                    const option = document.createElement('option');
                    const categoryName = typeof category === 'string' ? category : category.name;
                    option.value = categoryName;
                    option.textContent = categoryName;
                    reportCategorySelect.appendChild(option);
                });
            }
        }
    } catch (error) {
        console.error('カテゴリー読み込みエラー:', error);
    }
}

export function initReportsModule() {
    // Load categories when module initializes
    loadCategoriesForReport();

    reportForm.addEventListener('submit', handleReportSubmit);
    document.getElementById('exportCsvBtn').addEventListener('click', exportToCsv);
    document.getElementById('printReportBtn').addEventListener('click', printReport);
}