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

my $cgi = CGI->new;
binmode STDOUT, ':utf8';
print $cgi->header(-type => 'text/html; charset=utf-8');

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../../data");
my $order_id = $cgi->param('order_id') || 999;
my $user_name = $cgi->param('name') || 'Гость';
my $user_email = $cgi->param('email') || 'no-email@example.com';

# Загружаем заказ из корзины
my $order = $db->get_order($order_id) || TicketHub::Order->new(
    id => $order_id,
    user_id => 1,
    status => 'new',
);

# Меняем статус на "new" (оформлен)
$order->mark_new;
$order->created_at(scalar localtime(time)) unless $order->created_at;
$order->updated_at(scalar localtime(time));
$db->save_order($order);

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Заказ оформлен - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
    <style>
        .ticket { max-width: 600px; margin: 2rem auto; background: white; padding: 3rem; border-radius: 24px; box-shadow: 0 30px 60px rgba(0,0,0,0.3); }
        .ticket-header { text-align: center; background: var(--primary-gold); color: #1e1b4b; padding: 2rem; border-radius: 20px; margin-bottom: 2rem; }
    </style>
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav><a href="../index.html">Главная</a></nav>
    </header>

    <main style="padding: 2rem 5%;">
        <div class="ticket">
            <div class="ticket-header">
                <h1>✅ Заказ успешно оформлен!</h1>
                <h2>№ <strong>$order_id</strong></h2>
            </div>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 2rem; margin-bottom: 2rem;">
                <div>
                    <h3>Покупатель</h3>
                    <p><strong>$user_name</strong></p>
                    <p>$user_email</p>
                </div>
                <div>
                    <h3>Статус</h3>
                    <p style="color: #10b981; font-size: 1.2rem; font-weight: 700;">
                        <span>🟢 Оплачен</span>
                    </p>
                </div>
            </div>

            <div class="modern-table">
                <table>
                    <tr><th>Событие</th><th>Кол-во</th><th>Цена</th><th>Сумма</th></tr>
HTML

foreach my $item (@{ $order->items }) {
    my $item_event_id = $item->event_id || 0;
    my $item_quantity = $item->quantity || 0;
    my $item_unit_price = $item->unit_price || 0;
    my $item_total_price = $item->total_price || 0;
    print <<HTML;
                    <tr>
                        <td>ID $item_event_id</td>
                        <td>$item_quantity</td>
                        <td>$item_unit_price₽</td>
                        <td><strong>$item_total_price₽</strong></td>
                    </tr>
HTML
}

print <<HTML;
                </table>
                <div style="padding: 2rem; text-align: center; font-size: 1.5rem; font-weight: 800; background: var(--primary-gold); color: #1e1b4b; border-radius: 16px; margin-top: 1rem;">
                    ИТОГО: <strong>@{[$order->total_amount]}₽</strong>
                </div>
            </div>

            <div style="text-align: center; margin-top: 3rem; padding: 2rem; background: rgba(16,185,129,0.1); border-radius: 20px; border-left: 6px solid #10b981;">
                <h3>Что дальше?</h3>
                <p>Билеты отправлены на <strong>$user_email</strong></p>
                <p><a href="../index.html" class="btn">🎭 Новые события</a></p>
            </div>
        </div>
    </main>
</body>
</html>
HTML