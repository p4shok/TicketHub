#!/usr/bin/env perl
use strict;
use warnings;
use utf8;
use CGI;
use CGI::Session;
use CGI::Carp qw(fatalsToBrowser);
use FindBin qw($Bin);
use lib "$Bin/../lib";

use TicketHub::data::DB;
use TicketHub::Order;
use TicketHub::OrderItem;

my $cgi = CGI->new;
my $session = CGI::Session->new() or die CGI::Session->errstr;
print $cgi->header(-type => 'text/html; charset=utf-8');

my $db = TicketHub::data::DB->new;
my $action = $cgi->param('action') || '';
my $event_id = $cgi->param('event_id');
my $user_id = $cgi->param('user_id') || 1;

# Получаем/создаём корзину
my $order_id = $session->param('draft_order_id') || 100 + int(rand(1000));
$session->param('draft_order_id', $order_id);

my $order = $db->get_order($order_id) || 
    TicketHub::Order->new(id => $order_id, user_id => $user_id, status => 'draft');

if ($action eq 'add' && $event_id) {
    $order->add_item(
        event_id   => $event_id,
        quantity   => 1,
        unit_price => 2500,  # из БД потом
    );
    $db->save_order($order);
    print "<script>alert('Добавлено в корзину!');</script>";
}

if ($action eq 'remove' && $event_id) {
    # удаление логика
}

print <<HTML;
<!DOCTYPE html>
<html>
<head>
    <title>Корзина - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
    </nav>
    </header>

    <main style="padding: 4rem 5%;">
        <h1>🧾 Корзина (Заказ #$order_id)</h1>
        
        <div class="modern-table">
            <table>
                <tr><th>Событие</th><th>Кол-во</th><th>Цена</th><th>Сумма</th><th></th></tr>
HTML

foreach my $item (@{ $order->items }) {
    print "<tr>";
    print "<td>ID $item->{event_id}</td>";
    print "<td>$item->{quantity}</td>";
    print "<td>$item->{unit_price}₽</td>";
    print "<td><strong>" . $item->total_price . "₽</strong></td>";
    print "<td><form action='cart.cgi' method='POST'><input type='hidden' name='action' value='remove'><input type='hidden' name='event_id' value='$item->{event_id}'><button class='btn btn-secondary'>Удалить</button></form></td>";
    print "</tr>";
}

print <<HTML;
            </table>
            <div style="padding: 2rem; text-align: center;">
                <h2>Итого: <strong>$order->{total_amount}₽</strong></h2>
                <form action="order_submit.cgi" method="POST" style="margin-top: 2rem;">
                    <input type="hidden" name="order_id" value="$order_id">
                    <button class="btn" type="submit" style="width: 100%; font-size: 1.3rem;">✅ Оформить заказ</button>
                </form>
            </div>
        </div>
    </main>
</body>
</html>
HTML
