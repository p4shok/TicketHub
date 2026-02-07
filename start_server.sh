#!/bin/bash
# Скрипт для запуска TicketHub сервера

cd "$(dirname "$0")"

echo "=========================================="
echo "  TicketHub - Система заказа билетов"
echo "=========================================="
echo ""
echo "Запуск сервера на http://127.0.0.1:8000"
echo "Для остановки нажмите Ctrl+C"
echo ""
echo "Доступные страницы:"
echo "  - Главная:        http://127.0.0.1:8000/index.html"
echo "  - События:        http://127.0.0.1:8000/cgi-bin/events.cgi"
echo "  - Корзина:        http://127.0.0.1:8000/cgi-bin/cart.cgi"
echo "  - Заказы:         http://127.0.0.1:8000/cgi-bin/orders.cgi"
echo "  - Статистика:     http://127.0.0.1:8000/cgi-bin/statistics.cgi"
echo "  - Регистрация:    http://127.0.0.1:8000/cgi-bin/register.cgi"
echo "  - Вход:           http://127.0.0.1:8000/cgi-bin/login.cgi"
echo "  - Админ (события): http://127.0.0.1:8000/cgi-bin/admin_events.cgi"
echo ""
echo "=========================================="
echo ""

# Запускаем сервер из директории htdocs
cd htdocs
python3 -m http.server 8000 --bind 127.0.0.1 --cgi
