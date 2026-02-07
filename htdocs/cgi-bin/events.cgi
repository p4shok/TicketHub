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
my $events = $db->get_events || [];

# Фильтр
my $filter = $cgi->param('filter') || '';
my @filtered_events = grep {
    # Проверяем, что объект правильно десериализован
    next unless $_ && ref($_) && $_->can('is_published');
    # Показываем только опубликованные события
    ($_->is_published || 0) && (
        $filter eq '' || 
        index(lc($_->title || ''), lc($filter)) >= 0 || 
        index(lc($_->venue || ''), lc($filter)) >= 0 ||
        index(lc($_->performers || ''), lc($filter)) >= 0
    )
} @$events;

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>События - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav>
            <a href="../index.html">Главная</a>
            <a href="../cart.html">Корзина</a>
        </nav>
    </header>

    <main style="padding: 4rem 5%; max-width: 1400px; margin: 0 auto;">
        <h1>🎭 События из базы данных (<strong>@{[scalar @filtered_events]}</strong>)</h1>

        <form action="events.cgi" method="GET" style="max-width: 500px; margin-bottom: 3rem;">
            <div class="form-group">
                <input type="text" name="filter" value="$filter" placeholder="Фильтр по названию/месту...">
            </div>
            <button class="btn" type="submit">🔍 Искать</button>
        </form>

        <section class="card-grid">
HTML

foreach my $event (@filtered_events) {
    my $title = $event->title || '';
    my $start_time = $event->start_time || '';
    my $venue = $event->venue || '';
    my $base_price = $event->base_price || 0;
    my $description = $event->description || '';
    my $event_id = $event->id || 0;
    print <<HTML;
            <div class="event-card">
                <div class="event-header">
                    <div>
                        <h2 class="event-title">$title</h2>
                        <div class="event-meta">$start_time • $venue</div>
                    </div>
                    <div class="event-price">от $base_price₽</div>
                </div>
                <p>$description</p>
                <form action="cart.cgi" method="POST" style="margin-top: 1.5rem;">
                    <input type="hidden" name="event_id" value="$event_id">
                    <input type="hidden" name="action" value="add">
                    <input type="hidden" name="user_id" value="1">
                    <button class="btn" type="submit">🛒 Добавить в корзину</button>
                    <button class="btn btn-secondary" type="button" onclick="alert('Добавлено: $title!')">Быстро</button>
                </form>
            </div>
HTML
}

print <<HTML;
        </section>
    </main>
</body>
</html>
HTML