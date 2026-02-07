#!/usr/bin/env perl
use strict;
use warnings;
use utf8;
use CGI;
use CGI::Carp qw(fatalsToBrowser);
use FindBin qw($Bin);
use lib "$Bin/../../lib";

use TicketHub::data::DB;
use TicketHub::Event;

my $cgi = CGI->new;
binmode STDOUT, ':utf8';
print $cgi->header(-type => 'text/html; charset=utf-8');

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../../data");
my $action = $cgi->param('action') || '';
my $event_id = $cgi->param('event_id');
my $message = '';

# Обработка действий
if ($action eq 'create') {
    my $title = $cgi->param('title') || '';
    my $venue = $cgi->param('venue') || '';
    my $category = $cgi->param('category') || 'general';
    my $base_price = $cgi->param('base_price') || 0;
    
    if ($title && $venue) {
        my $new_id = $db->get_next_event_id();
        my $event = TicketHub::Event->new(
            id          => $new_id,
            title       => $title,
            venue       => $venue,
            category    => $category,
            base_price  => $base_price,
            description => $cgi->param('description') || '',
            start_time  => $cgi->param('start_time') || 'TBD',
            performers  => $cgi->param('performers') || '',
            is_published => 1,
        );
        $db->save_event($event);
        $message = "<span style='color: #10b981;'>✅ Событие '$title' создано (ID: $new_id)</span>";
    }
}

if ($action eq 'toggle' && $event_id) {
    my $event = $db->get_event($event_id);
    if ($event) {
        $event->is_published(!$event->is_published);
        $db->save_event($event);
        $message = "<span style='color: #3b82f6;'>🔄 Статус события $event_id изменён</span>";
    }
}

# Загружаем все события
my $events = $db->get_events || [];

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Админ: Мероприятия - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub Admin</a>
        <nav>
            <a href="../index.html">Главная</a>
            <a href="../orders.html">Заказы</a>
        </nav>
    </header>

    <main style="padding: 4rem 5%; max-width: 1400px; margin: 0 auto;">
        <h1>🛠 Управление мероприятиями</h1>
        
        <!-- Сообщение об успехе -->
        $message
        
        <div class="card-grid">
            <!-- Форма создания -->
            <div class="event-card">
                <h2>➕ Создать новое событие</h2>
                <form action="admin_events.cgi" method="POST">
                    <input type="hidden" name="action" value="create">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin-bottom: 1rem;">
                        <div class="form-group">
                            <label>Название события</label>
                            <input type="text" name="title" placeholder="Лебединое озеро" required>
                        </div>
                        <div class="form-group">
                            <label>Место проведения</label>
                            <input type="text" name="venue" placeholder="Большой театр" required>
                        </div>
                    </div>
                    <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div class="form-group">
                            <label>Категория</label>
                            <select name="category">
                                <option value="ballet">Балет</option>
                                <option value="concert">Концерт</option>
                                <option value="theater">Театр</option>
                                <option value="children">Детское</option>
                                <option value="general">Общее</option>
                            </select>
                        </div>
                        <div class="form-group">
                            <label>Цена (₽)</label>
                            <input type="number" name="base_price" min="0" value="1500">
                        </div>
                        <div class="form-group">
                            <label>Дата/время</label>
                            <input type="text" name="start_time" placeholder="2026-03-01 19:00">
                        </div>
                    </div>
                    <div class="form-group">
                        <label>Описание</label>
                        <textarea name="description" rows="3" placeholder="Краткое описание..."></textarea>
                    </div>
                    <button class="btn" type="submit" style="width: 100%;">🎭 Создать событие</button>
                </form>
            </div>

            <!-- Список событий -->
            <div class="event-card">
                <h2>📋 Текущие события (<strong>@{[scalar @$events]}</strong>)</h2>
                <div class="modern-table">
                    <table>
                        <tr>
                            <th>ID</th>
                            <th>Название</th>
                            <th>Категория</th>
                            <th>Место</th>
                            <th>Цена</th>
                            <th>Опубликовано</th>
                            <th>Действия</th>
                        </tr>
HTML

foreach my $event (@$events) {
    my $is_pub = $event->is_published;
    my $status = $is_pub ? '🟢 Да' : '🔴 Нет';
    my $status_class = $is_pub ? 'style="color: #10b981;"' : 'style="color: #ef4444;"';
    my $event_id = $event->id || 0;
    my $event_title = $event->title || '';
    my $event_category = $event->category || '';
    my $event_venue = $event->venue || '';
    my $event_price = $event->base_price || 0;
    my $toggle_text = $is_pub ? 'Скрыть' : 'Опубликовать';
    
    print <<HTML;
                        <tr>
                            <td><strong>$event_id</strong></td>
                            <td>$event_title</td>
                            <td>$event_category</td>
                            <td>$event_venue</td>
                            <td>$event_price₽</td>
                            <td $status_class>$status</td>
                            <td>
                                <form action="admin_events.cgi" method="POST" style="display: inline;">
                                    <input type="hidden" name="action" value="toggle">
                                    <input type="hidden" name="event_id" value="$event_id">
                                    <button class="btn btn-secondary" type="submit">$toggle_text</button>
                                </form>
                            </td>
                        </tr>
HTML
}

print <<HTML;
                    </table>
                </div>
            </div>
        </div>
    </main>

    <div style="text-align: center; padding: 4rem;">
        <a href="../index.html" class="btn">🏠 На главную</a>
    </div>
</body>
</html>
HTML
