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
my $order_id = $cgi->param('order_id') || 0;
my $format = $cgi->param('format') || 'html';  # html или text

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../../data");
my $order = $db->get_order($order_id);
my $all_events = $db->get_events || [];
my %events_by_id = map { $_->id => $_ } @$all_events;

binmode STDOUT, ':utf8';

if (!$order) {
    print $cgi->header(-type => 'text/html; charset=utf-8');
    print "<html><body><h1>Заказ не найден</h1></body></html>";
    exit;
}

if ($format eq 'text') {
    # Текстовый формат для печати/скачивания
    print $cgi->header(
        -type => 'text/plain; charset=utf-8',
        -attachment => "order_$order_id.txt"
    );
    
    print "=" x 50 . "\n";
    print "  ЗАКАЗ № $order_id\n";
    print "=" x 50 . "\n\n";
    print "Дата создания: " . ($order->created_at || 'Не указана') . "\n";
    print "Статус: " . ($order->status || 'Не указан') . "\n";
    print "Пользователь ID: " . ($order->user_id || 'Не указан') . "\n\n";
    print "-" x 50 . "\n";
    print "ПОЗИЦИИ ЗАКАЗА:\n";
    print "-" x 50 . "\n\n";
    
    my $item_num = 1;
    foreach my $item (@{$order->items || []}) {
        my $event = $events_by_id{$item->event_id};
        my $event_title = $event ? $event->title : "Событие ID: " . $item->event_id;
        print "$item_num. $event_title\n";
        print "   Количество: " . ($item->quantity || 0) . "\n";
        print "   Цена за шт.: " . ($item->unit_price || 0) . "₽\n";
        print "   Сумма: " . ($item->total_price || 0) . "₽\n\n";
        $item_num++;
    }
    
    print "-" x 50 . "\n";
    print "ИТОГО: " . ($order->total_amount || 0) . "₽\n";
    print "=" x 50 . "\n";
    exit;
}

# HTML формат
# binmode уже установлен выше
print $cgi->header(-type => 'text/html; charset=utf-8');

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Документ заказа #$order_id - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
    <style>
        \@media print {
            .no-print { display: none; }
        }
        .document {
            max-width: 800px;
            margin: 2rem auto;
            background: white;
            padding: 3rem;
            border-radius: 20px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.1);
        }
        .document-header {
            text-align: center;
            border-bottom: 3px solid var(--primary-gold);
            padding-bottom: 2rem;
            margin-bottom: 2rem;
        }
    </style>
</head>
<body>
    <div class="document">
        <div class="document-header">
            <h1>ЗАКАЗ № $order_id</h1>
            <p>TicketHub - Система заказа билетов</p>
        </div>
        
        <div style="margin-bottom: 2rem;">
            <p><strong>Дата создания:</strong> @{[$order->created_at || 'Не указана']}</p>
            <p><strong>Статус:</strong> <span style="color: #10b981; font-weight: 600;">@{[$order->status || 'Не указан']}</span></p>
            <p><strong>Пользователь ID:</strong> @{[$order->user_id || 'Не указан']}</p>
        </div>
        
        <div class="modern-table">
            <h2>Позиции заказа</h2>
            <table>
                <thead>
                    <tr>
                        <th>№</th>
                        <th>Событие</th>
                        <th>Количество</th>
                        <th>Цена за шт.</th>
                        <th>Сумма</th>
                    </tr>
                </thead>
                <tbody>
HTML

my $item_num = 1;
foreach my $item (@{$order->items || []}) {
    my $event = $events_by_id{$item->event_id};
    my $event_title = $event ? $event->title : "Событие ID: " . $item->event_id;
    my $quantity = $item->quantity || 0;
    my $unit_price = $item->unit_price || 0;
    my $total_price = $item->total_price || 0;
    
    print <<HTML;
                    <tr>
                        <td>$item_num</td>
                        <td>$event_title</td>
                        <td>$quantity</td>
                        <td>$unit_price₽</td>
                        <td><strong>$total_price₽</strong></td>
                    </tr>
HTML
    $item_num++;
}

print <<HTML;
                </tbody>
                <tfoot>
                    <tr style="background: var(--primary-gold); color: #1e1b4b; font-weight: 800;">
                        <td colspan="4" style="text-align: right;">ИТОГО:</td>
                        <td>@{[$order->total_amount || 0]}₽</td>
                    </tr>
                </tfoot>
            </table>
        </div>
        
        <div style="text-align: center; margin-top: 3rem; padding-top: 2rem; border-top: 2px solid #e5e7eb;">
            <p style="color: var(--text-muted);">Документ сгенерирован автоматически</p>
        </div>
    </div>
    
    <div class="no-print" style="text-align: center; padding: 2rem;">
        <a href="order_document.cgi?order_id=$order_id&format=text" class="btn">📥 Скачать как текст</a>
        <button class="btn" onclick="window.print()">🖨 Печать</button>
        <a href="orders.cgi" class="btn btn-secondary">← Назад к заказам</a>
    </div>
</body>
</html>
HTML
