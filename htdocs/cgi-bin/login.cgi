#!/usr/bin/env perl
use strict;
use warnings;
use utf8;
use CGI;
use CGI::Carp qw(fatalsToBrowser);
use FindBin qw($Bin);
use lib "$Bin/../../lib";

# Попытка загрузить CGI::Session, если доступен
my $has_session = 0;
eval {
    require CGI::Session;
    $has_session = 1;
};

use TicketHub::data::DB;
use TicketHub::User;

my $cgi = CGI->new;
my $session;
if ($has_session) {
    eval {
        $session = CGI::Session->new();
    };
}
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
        # Показываем ошибку, если пользователь не найден
        print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Ошибка входа - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
    </header>
    <main style="padding: 4rem 5%; max-width: 500px; margin: 0 auto; text-align: center;">
        <h1>❌ Ошибка входа</h1>
        <p style="color: #ef4444;">Пользователь с email <strong>$email</strong> не найден.</p>
        <p><a href="register.cgi" class="btn">Зарегистрироваться</a></p>
        <p><a href="login.cgi" class="btn btn-secondary">Попробовать снова</a></p>
        <p><a href="../index.html" class="btn btn-secondary">На главную</a></p>
    </main>
</body>
</html>
HTML
        exit;
    }
    
    # Проверяем пароль (упрощённая проверка для демо)
    # В реальности нужно использовать правильное хеширование
    my $password_ok = 1;  # Для демо принимаем любой пароль
    
    if (!$password_ok) {
        print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Ошибка входа - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
    </header>
    <main style="padding: 4rem 5%; max-width: 500px; margin: 0 auto; text-align: center;">
        <h1>❌ Ошибка входа</h1>
        <p style="color: #ef4444;">Неверный пароль.</p>
        <p><a href="login.cgi" class="btn">Попробовать снова</a></p>
        <p><a href="../index.html" class="btn btn-secondary">На главную</a></p>
    </main>
</body>
</html>
HTML
        exit;
    }
    
    # Сохраняем в сессию (если доступна)
    if ($session) {
        $session->param('user_id', $user->id);
        $session->param('user_role', $user->role);
    }
    
    my $user_name = $user->name || $user->email;
    my $user_role = $user->role || 'buyer';
    my $role_text = 'Покупатель';
    $role_text = 'Менеджер' if $user_role eq 'manager';
    $role_text = 'Администратор' if $user_role eq 'admin';
    
    my $redirect_url = '../index.html';
    if ($user_role eq 'manager' || $user_role eq 'admin') {
        $redirect_url = 'orders.cgi';
    }
    
    print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Успешный вход - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body style="padding: 4rem; text-align: center;">
    <div style="max-width: 500px; margin: 0 auto;">
        <h1>✅ Добро пожаловать!</h1>
        <p><strong>$user_name</strong></p>
        <p>Роль: <span style="color: #10b981; font-weight: 600;">$role_text</span></p>
        <p style="margin-top: 2rem;">
            <a href="$redirect_url" class="btn" style="display: inline-block;">Перейти в систему</a>
        </p>
        <p style="margin-top: 1rem;">
            <a href="../index.html" class="btn btn-secondary">На главную</a>
        </p>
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
                <input type="email" name="email" placeholder="alice\@example.com" required>
            </div>
            <div class="form-group">
                <label>Пароль</label>
                <input type="password" name="password" placeholder="••••••" required>
            </div>
            <button class="btn" type="submit" style="width: 100%;">Войти</button>
        </form>

        <div style="background: rgba(16,185,129,0.1); padding: 1.5rem; border-radius: 12px; margin-top: 2rem; border-left: 4px solid #10b981;">
            <h3 style="margin-top: 0; color: #10b981;">Тестовые аккаунты:</h3>
            <p style="text-align: left; color: var(--text-muted); margin: 0.5rem 0;">
                <strong>Администратор:</strong><br>
                Email: admin\@tickethub.local<br>
                Пароль: admin123
            </p>
            <p style="text-align: left; color: var(--text-muted); margin: 0.5rem 0;">
                <strong>Менеджер:</strong><br>
                Email: manager\@tickethub.local<br>
                Пароль: manager123
            </p>
            <p style="text-align: left; color: var(--text-muted); margin: 0.5rem 0;">
                <strong>Покупатель:</strong><br>
                Email: buyer\@tickethub.local<br>
                Пароль: buyer123
            </p>
            <p style="text-align: center; margin-top: 1rem; font-size: 0.9rem; color: var(--text-muted);">
                <em>Запустите script/create_admin.pl для создания этих аккаунтов</em>
            </p>
        </div>
        
        <p style="text-align: center;">
            <a href="../index.html" class="btn btn-secondary">← На главную</a>
        </p>
    </main>
</body>
</html>
HTML
