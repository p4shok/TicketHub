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
my $filter_type = $cgi->param('filter_type') || 'category';  # category или title

# Загружаем данные
my $all_orders = $db->get_orders || [];
my $all_events = $db->get_events || [];

# Создаём хэш событий для быстрого доступа
my %events_by_id = map { $_->id => $_ } @$all_events;

# Собираем статистику
my %stats_by_category = ();
my %stats_by_title = ();
my $total_revenue = 0;
my $total_tickets = 0;

foreach my $order (@$all_orders) {
    next if $order->status eq 'draft' || $order->status eq 'cancelled';
    
    foreach my $item (@{$order->items || []}) {
        my $event = $events_by_id{$item->event_id};
        next unless $event;
        
        my $revenue = $item->total_price || 0;
        my $quantity = $item->quantity || 0;
        
        $total_revenue += $revenue;
        $total_tickets += $quantity;
        
        # Статистика по категории
        my $category = $event->category || 'general';
        if (!exists $stats_by_category{$category}) {
            $stats_by_category{$category} = { revenue => 0, tickets => 0, events => {} };
        }
        $stats_by_category{$category}->{revenue} += $revenue;
        $stats_by_category{$category}->{tickets} += $quantity;
        
        # Статистика по названию
        my $title = $event->title || 'Без названия';
        if (!exists $stats_by_title{$title}) {
            $stats_by_title{$title} = { revenue => 0, tickets => 0, category => $category };
        }
        $stats_by_title{$title}->{revenue} += $revenue;
        $stats_by_title{$title}->{tickets} += $quantity;
    }
}

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Статистика продаж - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
    <style>
        .stat-card {
            background: var(--glass);
            backdrop-filter: blur(20px);
            border: 1px solid var(--glass-dark);
            border-radius: 20px;
            padding: 2rem;
            margin-bottom: 2rem;
        }
        .stat-number {
            font-size: 2.5rem;
            font-weight: 800;
            color: var(--primary-gold);
            margin: 1rem 0;
        }
    </style>
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav>
            <a href="../index.html">Главная</a>
            <a href="orders.cgi">Заказы</a>
            <a href="admin_events.cgi">Мероприятия</a>
        </nav>
    </header>

    <main style="padding: 4rem 5%; max-width: 1400px; margin: 0 auto;">
        <a name="top"></a>
        <h1>📊 Статистика продаж билетов</h1>

        <!-- Общая статистика -->
        <div class="card-grid" style="grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); margin-bottom: 3rem;">
            <div class="stat-card">
                <h3>💰 Общая выручка</h3>
                <div class="stat-number">$total_revenue₽</div>
            </div>
            <div class="stat-card">
                <h3>🎫 Всего билетов</h3>
                <div class="stat-number">$total_tickets</div>
            </div>
            <div class="stat-card">
                <h3>🎭 Событий</h3>
                <div class="stat-number">@{[scalar keys %stats_by_title]}</div>
            </div>
        </div>

        <!-- Переключатель фильтра -->
        <div style="text-align: center; margin-bottom: 2rem;">
            <form action="statistics.cgi" method="GET" style="display: inline-block;">
                <input type="hidden" name="filter_type" value="category">
                <button class="btn @{[$filter_type eq 'category' ? '' : 'btn-secondary']}" type="submit">По категориям</button>
            </form>
            <form action="statistics.cgi" method="GET" style="display: inline-block;">
                <input type="hidden" name="filter_type" value="title">
                <button class="btn @{[$filter_type eq 'title' ? '' : 'btn-secondary']}" type="submit">По названиям</button>
            </form>
        </div>

HTML

if ($filter_type eq 'category') {
    print <<HTML;
        <div class="modern-table">
            <h2>📈 Статистика по категориям</h2>
            <table>
                <thead>
                    <tr>
                        <th>Категория</th>
                        <th>Выручка</th>
                        <th>Билетов продано</th>
                        <th>Средний чек</th>
                    </tr>
                </thead>
                <tbody>
HTML
    
    # Сортируем по выручке
    my @sorted_categories = sort { 
        $stats_by_category{$b}->{revenue} <=> $stats_by_category{$a}->{revenue} 
    } keys %stats_by_category;
    
    foreach my $cat (@sorted_categories) {
        my $stat = $stats_by_category{$cat};
        my $revenue = $stat->{revenue};
        my $tickets = $stat->{tickets};
        my $avg = $tickets > 0 ? int($revenue / $tickets) : 0;
        
        my $cat_name = $cat;
        $cat_name = 'Балет' if $cat eq 'ballet';
        $cat_name = 'Концерт' if $cat eq 'concert';
        $cat_name = 'Театр' if $cat eq 'theater';
        $cat_name = 'Детское' if $cat eq 'children';
        $cat_name = 'Общее' if $cat eq 'general';
        
        print <<HTML;
                    <tr>
                        <td><strong>$cat_name</strong></td>
                        <td><strong style="color: var(--primary-gold);">$revenue₽</strong></td>
                        <td>$tickets</td>
                        <td>$avg₽</td>
                    </tr>
HTML
    }
    
    print <<HTML;
                </tbody>
            </table>
        </div>
HTML
} else {
    print <<HTML;
        <div class="modern-table">
            <h2>📈 Статистика по названиям событий</h2>
            <table>
                <thead>
                    <tr>
                        <th>Название события</th>
                        <th>Категория</th>
                        <th>Выручка</th>
                        <th>Билетов продано</th>
                        <th>Средний чек</th>
                    </tr>
                </thead>
                <tbody>
HTML
    
    # Сортируем по выручке
    my @sorted_titles = sort { 
        $stats_by_title{$b}->{revenue} <=> $stats_by_title{$a}->{revenue} 
    } keys %stats_by_title;
    
    foreach my $title (@sorted_titles) {
        my $stat = $stats_by_title{$title};
        my $revenue = $stat->{revenue};
        my $tickets = $stat->{tickets};
        my $category = $stat->{category} || 'general';
        my $avg = $tickets > 0 ? int($revenue / $tickets) : 0;
        
        my $cat_name = $category;
        $cat_name = 'Балет' if $category eq 'ballet';
        $cat_name = 'Концерт' if $category eq 'concert';
        $cat_name = 'Театр' if $category eq 'theater';
        $cat_name = 'Детское' if $category eq 'children';
        $cat_name = 'Общее' if $category eq 'general';
        
        print <<HTML;
                    <tr>
                        <td><strong>$title</strong></td>
                        <td>$cat_name</td>
                        <td><strong style="color: var(--primary-gold);">$revenue₽</strong></td>
                        <td>$tickets</td>
                        <td>$avg₽</td>
                    </tr>
HTML
    }
    
    print <<HTML;
                </tbody>
            </table>
        </div>
HTML
}

print <<HTML;
        <div style="text-align: center; margin-top: 3rem;">
            <a href="#top" class="btn btn-secondary">↑ Наверх</a>
            <a href="../index.html" class="btn">🏠 Главная</a>
            <button class="btn" onclick="window.print()" style="margin-left: 1rem;">🖨 Печать</button>
        </div>
    </main>
</body>
</html>
HTML
