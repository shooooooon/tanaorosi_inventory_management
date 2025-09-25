// core/notification.js

// ローディング表示
export function showLoading() {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.add('show');
    }
}

// ローディング非表示
export function hideLoading() {
    const loading = document.getElementById('loading');
    if (loading) {
        loading.classList.remove('show');
    }
}

// 通知表示
export function showNotification(message, type = 'info') {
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
