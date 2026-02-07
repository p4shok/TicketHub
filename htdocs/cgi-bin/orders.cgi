#!/usr/bin/env perl
use strict;
use warnings;
use utf8;
use CGI;
use CGI::Carp qw(fatalsToBrowser);
use FindBin qw($Bin);
use lib "$Bin/../../lib";

use TicketHub::data::DB;
use TicketHub::Order;
use TicketHub::Event;

my $cgi = CGI->new;
binmode STDOUT, ':utf8';
print $cgi->header(-type => 'text/html; charset=utf-8');

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../../data");
my $action = $cgi->param('action') || '';
my $order_id = $cgi->param('order_id') || 0;
my $status = $cgi->param('status') || '';
my $filter_status = $cgi->param('filter_status') || '';

# Обработка изменения статуса заказа (для менеджера)
if ($action eq 'update_status' && $order_id && $status) {
    my $order = $db->get_order($order_id);
    if ($order) {
        if ($status eq 'new') { $order->mark_new; }
        elsif ($status eq 'paid') { $order->mark_paid; }
        elsif ($status eq 'cancelled') { $order->mark_cancelled; }
        elsif ($status eq 'completed') { $order->mark_completed; }
        $order->updated_at(scalar localtime(time));
        $db->save_order($order);
    }
}

# Загружаем все заказы
my $all_orders = $db->get_orders || [];

# Фильтрация по статусу
my @filtered_orders = @$all_orders;
if ($filter_status) {
    @filtered_orders = grep { $_->status eq $filter_status } @filtered_orders;
}

# Сортируем по дате создания (новые первыми)
@filtered_orders = sort { 
    my $a_time = $a->created_at || 0;
    my $b_time = $b->created_at || 0;
    $b_time <=> $a_time;
} @filtered_orders;

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Заказы - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav>
            <a href="../index.html">Главная</a>
            <a href="events.cgi">События</a>
            <a href="statistics.cgi">Статистика</a>
        </nav>
    </header>

    <main style="padding: 4rem 5%; max-width: 1400px; margin: 0 auto;">
        <a name="top"></a>
        <h1>📜 Управление заказами</h1>
        <p style="color: var(--text-muted); margin-bottom: 2rem;">Всего заказов: <strong>@{[scalar @filtered_orders]}</strong></p>

        <div class="modern-table">
            <div style="padding: 1.5rem; background: linear-gradient(135deg, rgba(30,41,59,0.1) 0%, transparent); border-radius: 20px 20px 0 0;">
                <form action="orders.cgi" method="GET" style="display: flex; gap: 1rem; align-items: center; flex-wrap: wrap;">
                    <div class="form-group" style="margin: 0;">
                        <label>Фильтр по статусу</label>
                        <select name="filter_status">
                            <option value="">Все заказы</option>
                            <option value="draft" @{[$filter_status eq 'draft' ? 'selected' : '']}>Черновик</option>
                            <option value="new" @{[$filter_status eq 'new' ? 'selected' : '']}>Новый</option>
                            <option value="paid" @{[$filter_status eq 'paid' ? 'selected' : '']}>Оплачен</option>
                            <option value="cancelled" @{[$filter_status eq 'cancelled' ? 'selected' : '']}>Отменён</option>
                            <option value="completed" @{[$filter_status eq 'completed' ? 'selected' : '']}>Завершён</option>
                        </select>
                    </div>
                    <button class="btn" type="submit">🔄 Применить фильтр</button>
                    <a href="orders.cgi" class="btn btn-secondary">Сбросить</a>
                </form>
            </div>
            
            <table>
                <thead>
                    <tr>
                        <th>ID заказа</th>
                        <th>Пользователь ID</th>
                        <th>Дата создания</th>
                        <th>Статус</th>
                        <th>Сумма</th>
                        <th>Позиций</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
HTML

foreach my $order (@filtered_orders) {
    my $oid = $order->id || 0;
    my $uid = $order->user_id || 0;
    my $order_status = $order->status || 'draft';
    my $order_total = $order->total_amount || 0;
    my $items_count = scalar @{$order->items || []};
    my $created = $order->created_at || 'Не указана';
    
    my $status_color = '#6b7280';
    my $status_text = $order_status;
    if ($order_status eq 'paid') { $status_color = '#10b981'; $status_text = 'Оплачен'; }
    elsif ($order_status eq 'new') { $status_color = '#3b82f6'; $status_text = 'Новый'; }
    elsif ($order_status eq 'cancelled') { $status_color = '#ef4444'; $status_text = 'Отменён'; }
    elsif ($order_status eq 'completed') { $status_color = '#8b5cf6'; $status_text = 'Завершён'; }
    elsif ($order_status eq 'draft') { $status_color = '#f59e0b'; $status_text = 'Черновик'; }
    
    print <<HTML;
                    <tr>
                        <td><strong>#$oid</strong></td>
                        <td>#$uid</td>
                        <td>$created</td>
                        <td><span style="color: $status_color; font-weight: 600;">$status_text</span></td>
                        <td><strong>$order_total₽</strong></td>
                        <td>$items_count</td>
                        <td>
                            <form action="orders.cgi" method="POST" style="display: inline-block; margin-right: 0.5rem;">
                                <input type="hidden" name="action" value="update_status">
                                <input type="hidden" name="order_id" value="$oid">
                                <select name="status" onchange="this.form.submit()" style="padding: 0.5rem; border-radius: 8px;">
                                    <option value="new" @{[$order_status eq 'new' ? 'selected' : '']}>Новый</option>
                                    <option value="paid" @{[$order_status eq 'paid' ? 'selected' : '']}>Оплачен</option>
                                    <option value="cancelled" @{[$order_status eq 'cancelled' ? 'selected' : '']}>Отменить</option>
                                    <option value="completed" @{[$order_status eq 'completed' ? 'selected' : '']}>Завершить</option>
                                </select>
                            </form>
                            <a href="order_document.cgi?order_id=$oid" class="btn btn-secondary" style="display: inline-block; padding: 0.5rem 1rem;">📄 Документ</a>
                        </td>
                    </tr>
HTML
}

print <<HTML;
                </tbody>
            </table>
        </div>

        <div style="text-align: center; margin-top: 3rem;">
            <a href="#top" class="btn btn-secondary">↑ Наверх</a>
            <a href="../index.html" class="btn">🏠 Главная</a>
        </div>
    </main>
</body>
</html>
HTML
