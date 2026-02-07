#!/usr/bin/env perl
use strict;
use warnings;
use utf8;
use CGI;
use CGI::Session;
use CGI::Carp qw(fatalsToBrowser);
use FindBin qw($Bin);
use lib "$Bin/../../lib";

use TicketHub::data::DB;
use TicketHub::User;

my $cgi = CGI->new;
my $session = CGI::Session->new() or die CGI::Session->errstr;
binmode STDOUT, ':utf8';
print $cgi->header(-type => 'text/html; charset=utf-8');

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../../data");
my $email = $cgi->param('email') || '';
my $password = $cgi->param('password') || '';
my $action = $cgi->param('action') || '';

if ($action eq 'login' && $email && $password) {
    # Ищем пользователя по email
    my $user = $db->get_user_by_email($email);
    
    if (!$user) {
        # Создаём нового пользователя (демо-режим)
        my $new_id = $db->get_next_user_id();
        $user = TicketHub::User->new(
            id => $new_id,
            email => $email,
            password_hash => 'fakehash',
            name => $email,
            role => 'buyer',
        );
        $db->save_user($user);
    }
    
    $session->param('user_id', $user->id);
    $session->param('user_role', $user->role);
    
    my $user_name = $user->name || $user->email;
    my $user_role = $user->role || 'buyer';
    print <<HTML;
    <!DOCTYPE html>
    <html>
    <head><title>Успешный вход</title><link rel="stylesheet" href="../css/style.css"></head>
    <body style="padding: 4rem; text-align: center;">
        <div style="max-width: 500px; margin: 0 auto;">
            <h1>✅ Добро пожаловать!</h1>
            <p><strong>$user_name</strong> (<span style="color: #10b981;">$user_role</span>)</p>
            <p><a href="../index.html" class="btn" style="display: inline-block;">Перейти на главную</a></p>
        </div>
    </body>
    </html>
HTML
    exit;
}

print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Вход - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav>
            <a href="../index.html">Главная</a>
        </nav>
    </header>

    <main style="padding: 6rem 5%; max-width: 500px; margin: 0 auto;">
        <h1>🔐 Вход в систему</h1>
        
        <form action="login.cgi" method="POST">
            <input type="hidden" name="action" value="login">
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="email" placeholder="alice@example.com" required>
            </div>
            <div class="form-group">
                <label>Пароль</label>
                <input type="password" name="password" placeholder="••••••" required>
            </div>
            <button class="btn" type="submit" style="width: 100%;">Войти</button>
        </form>

        <p style="text-align: center; margin-top: 2rem; color: var(--text-muted);">
            Демо: alice@example.com / 123456
        </p>
        
        <p style="text-align: center;">
            <a href="../index.html" class="btn btn-secondary">← На главную</a>
        </p>
    </main>
</body>
</html>
HTML
