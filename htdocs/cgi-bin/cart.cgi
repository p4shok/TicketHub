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
use TicketHub::Order;
use TicketHub::OrderItem;

my $cgi = CGI->new;
binmode STDOUT, ':utf8';

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../../data");
my $action = $cgi->param('action') || '';
my $event_id = $cgi->param('event_id') || 0;
my $item_id = $cgi->param('item_id') || 0;
my $user_id = $cgi->param('user_id') || 1;

# Создаём/берём корзину пользователя (простая логика)
my $order_id = 999;  # фиксированный draft-заказ для demo
my $order = $db->get_order($order_id);
if (!$order) {
    $order = TicketHub::Order->new(
        id      => $order_id,
        user_id => $user_id,
        status  => 'draft',
    );
    $db->save_order($order);
}

if ($action eq 'remove') {
    my $removed = 0;
    if ($item_id && $item_id > 0) {
        my $before_count = scalar @{$order->items || []};
        $order->remove_item_by_id($item_id);
        my $after_count = scalar @{$order->items || []};
        $removed = ($before_count > $after_count);
    } elsif ($event_id && $event_id > 0) {
        # Удаляем первый найденный item с таким event_id
        my @items = @{$order->items || []};
        my $before_count = scalar @items;
        @items = grep { $_->event_id != $event_id } @items;
        $order->items(\@items);
        $order->_recalc_total;
        $removed = ($before_count > scalar @items);
    }
    
    if ($removed) {
        $db->save_order($order);
        # Показываем страницу с автоматическим редиректом
        print $cgi->header(-type => 'text/html; charset=utf-8');
        print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="0;url=/cgi-bin/cart.cgi">
    <title>Удалено из корзины - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <div style="padding: 4rem; text-align: center;">
        <h1>✅ Товар удалён из корзины</h1>
        <p>Товар успешно удалён из корзины.</p>
        <p>Перенаправление на страницу корзины...</p>
        <p><a href="/cgi-bin/cart.cgi" class="btn">Перейти в корзину</a></p>
        <script>
            setTimeout(function() {
                window.location.href = '/cgi-bin/cart.cgi';
            }, 500);
        </script>
    </div>
</body>
</html>
HTML
        exit;
    }
}

if ($action eq 'add' && $event_id) {
    # Загружаем событие для цены
    my $event = $db->get_event($event_id) || TicketHub::Event->new(
        id => $event_id,
        base_price => 2500,
    );
    
    $order->add_item(
        event_id   => $event_id,
        quantity   => 1,
        unit_price => $event->base_price,
    );
    $db->save_order($order);
    
    # Показываем страницу с автоматическим редиректом (на случай проблем с серверным редиректом)
    print $cgi->header(-type => 'text/html; charset=utf-8');
    my $event_title = $event->title || "Событие #$event_id";
    print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="0;url=/cgi-bin/cart.cgi">
    <title>Добавлено в корзину - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <div style="padding: 4rem; text-align: center;">
        <h1>✅ Товар добавлен в корзину!</h1>
        <p><strong>$event_title</strong> успешно добавлен в корзину.</p>
        <p>Перенаправление на страницу корзины...</p>
        <p><a href="/cgi-bin/cart.cgi" class="btn">Перейти в корзину</a></p>
        <script>
            setTimeout(function() {
                window.location.href = '/cgi-bin/cart.cgi';
            }, 500);
        </script>
    </div>
</body>
</html>
HTML
    exit;
}

# Если дошли сюда, значит просто показываем корзину (GET запрос)
print $cgi->header(-type => 'text/html; charset=utf-8');

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Корзина - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav>
            <a href="../index.html">Главная</a>
            <a href="../events.html">События</a>
        </nav>
    </header>

    <main style="padding: 4rem 5%; max-width: 1000px; margin: 0 auto;">
        <h1>🧾 Корзина покупателя #$user_id</h1>
        <p><strong>Заказ (draft): #$order_id</strong> | <strong>Итого: @{[$order->total_amount]}₽</strong></p>

        <div class="modern-table">
            <table>
                <thead>
                    <tr>
                        <th>Событие ID</th>
                        <th>Количество</th>
                        <th>Цена за шт.</th>
                        <th>Сумма</th>
                        <th>Действия</th>
                    </tr>
                </thead>
                <tbody>
HTML

foreach my $item (@{ $order->items }) {
    my $item_event_id = $item->event_id || 0;
    my $item_quantity = $item->quantity || 0;
    my $item_unit_price = $item->unit_price || 0;
    my $item_total_price = $item->total_price || 0;
    print <<HTML;
                    <tr>
                        <td>#$item_event_id</td>
                        <td>$item_quantity</td>
                        <td>$item_unit_price₽</td>
                        <td><strong>$item_total_price₽</strong></td>
                        <td>
                            <form action="cart.cgi" method="POST" style="display:inline;">
                                <input type="hidden" name="action" value="remove">
                                <input type="hidden" name="item_id" value="@{[$item->id || 0]}">
                                <input type="hidden" name="event_id" value="$item_event_id">
                                <button class="btn btn-secondary" type="submit">🗑 Удалить</button>
                            </form>
                        </td>
                    </tr>
HTML
}

print <<HTML;
                </tbody>
            </table>
            
            <div style="padding: 2rem; text-align: center; background: linear-gradient(135deg, rgba(212,175,55,0.1)); border-radius: 16px; margin-top: 1rem;">
                <h2 style="color: #d4af37;">Общая сумма: <strong>@{[$order->total_amount]}₽</strong></h2>
                <form action="order_submit.cgi" method="POST" style="margin-top: 1.5rem;">
                    <input type="hidden" name="order_id" value="$order_id">
                    <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 1rem;">
                        <div class="form-group">
                            <label>Имя</label>
                            <input type="text" name="name" placeholder="Иванов Иван" required>
                        </div>
                        <div class="form-group">
                            <label>Email</label>
                            <input type="email" name="email" placeholder="ivan\@\example.com" required>
                        </div>
                    </div>
                    <button class="btn" type="submit" style="width: 100%; font-size: 1.2rem;">✅ Оформить заказ</button>
                </form>
            </div>
        </div>

        <div style="text-align: center; margin-top: 3rem;">
            <a href="../events.html" class="btn">Продолжить покупки</a>
            <a href="../index.html" class="btn btn-secondary">🏠 Главная</a>
        </div>
    </main>
</body>
</html>
HTML
