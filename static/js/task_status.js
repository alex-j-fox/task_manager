document.addEventListener('DOMContentLoaded', function() {
    // Находим все элементы статуса
    document.querySelectorAll('.status-badge').forEach(function(badge) {
        const taskId = badge.dataset.taskId;
        const dropdown = badge.querySelector('.status-dropdown');
        const currentStatus = badge.querySelector('.current-status');

        // Клик по статусу - открываем выпадающий список
        badge.addEventListener('click', function(e) {
            e.stopPropagation();

            // Закрываем все другие открытые дропдауны
            document.querySelectorAll('.status-dropdown.show').forEach(function(d) {
                if (d !== dropdown) {
                    d.classList.remove('show');
                }
            });

            // Переключаем текущий дропдаун
            dropdown.classList.toggle('show');
        });

        // Выбор нового статуса
        dropdown.querySelectorAll('.status-item').forEach(function(item) {
            item.addEventListener('click', function(e) {
                e.stopPropagation();

                const statusId = this.dataset.statusId;
                const statusName = this.dataset.statusName;
                const statusColor = this.dataset.statusColor || 'secondary';

                // Отправляем запрос на обновление
                updateTaskStatus(taskId, statusId, statusName, statusColor, badge, dropdown);
            });
        });

        // Закрываем при клике вне дропдауна
        document.addEventListener('click', function() {
            dropdown.classList.remove('show');
        });
    });
});

function updateTaskStatus(taskId, statusId, statusName, statusColor, badgeElement, dropdownElement) {
    // Получаем CSRF токен
    const csrfToken = document.querySelector('[name=csrfmiddlewaretoken]')?.value ||
        document.querySelector('input[name="csrfmiddlewaretoken"]')?.value;

    // Показываем индикатор загрузки
    const currentStatus = badgeElement.querySelector('.current-status');
    const originalText = currentStatus.textContent;
    currentStatus.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span>';
    currentStatus.style.pointerEvents = 'none';

    // Отправляем запрос
    fetch(`/tasks/api/task/${taskId}/update-status/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken,
        },
        body: JSON.stringify({ status_id: statusId })
    })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Обновляем отображение статуса
                currentStatus.textContent = statusName;

                // Добавляем анимацию успеха
                badgeElement.style.transition = 'background-color 0.3s ease';
                badgeElement.style.backgroundColor = '';
                setTimeout(() => {
                    badgeElement.style.backgroundColor = `${statusColor}`;
                }, 500);

                // Закрываем дропдаун
                dropdownElement.classList.remove('show');

                // Обновляем счётчик или другие элементы (опционально)
                updateTaskCounters();
            } else {
                // Показываем ошибку
                currentStatus.textContent = originalText;
                badgeElement.style.backgroundColor = '#f8d7da';
                setTimeout(() => {
                    badgeElement.style.backgroundColor = '';
                }, 2000);

                showNotification('Ошибка при обновлении статуса', 'danger');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            currentStatus.textContent = originalText;
            showNotification('Ошибка соединения', 'danger');
        })
        .finally(() => {
            currentStatus.style.pointerEvents = 'auto';
        });
}

function updateTaskCounters() {
    // Обновляем счётчики статусов, если они есть на странице
    // Можно перезагрузить данные через AJAX или просто обновить числа
}

function showNotification(message, type = 'info') {
    // Простое уведомление
    const existing = document.querySelector('.task-status-notification');
    if (existing) {
        existing.remove();
    }

    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show task-status-notification`;
    alert.style.position = 'fixed';
    alert.style.top = '20px';
    alert.style.right = '20px';
    alert.style.zIndex = '9999';
    alert.style.maxWidth = '400px';
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(alert);

    setTimeout(() => {
        alert.classList.remove('show');
        setTimeout(() => alert.remove(), 300);
    }, 3000);
}