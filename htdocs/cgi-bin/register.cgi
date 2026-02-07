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
my $name = $cgi->param('name') || '';
my $action = $cgi->param('action') || '';

if ($action eq 'register' && $email && $password) {
    # Проверяем, не существует ли уже пользователь
    my $existing = $db->get_user_by_email($email);
    
    if ($existing) {
        print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Ошибка регистрации - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
    </header>
    <main style="padding: 4rem 5%; max-width: 500px; margin: 0 auto; text-align: center;">
        <h1>❌ Ошибка регистрации</h1>
        <p style="color: #ef4444;">Пользователь с email <strong>$email</strong> уже существует.</p>
        <p><a href="register.cgi" class="btn">Попробовать снова</a></p>
        <p><a href="../index.html" class="btn btn-secondary">На главную</a></p>
    </main>
</body>
</html>
HTML
        exit;
    }
    
    # Создаём нового пользователя
    my $new_id = $db->get_next_user_id();
    my $user = TicketHub::User->new(
        id => $new_id,
        email => $email,
        password_hash => 'hashed_' . $password,  # В реальности использовать Digest::SHA
        name => $name || $email,
        role => 'buyer',
        create_at => scalar localtime(time),
    );
    
    $db->save_user($user);
    
    # Автоматически входим (если сессии доступны)
    if ($session) {
        $session->param('user_id', $user->id);
        $session->param('user_role', $user->role);
    }
    
    my $user_name = $user->name || $user->email;
    print <<HTML;
<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <title>Регистрация успешна - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
    </header>
    <main style="padding: 4rem 5%; max-width: 500px; margin: 0 auto; text-align: center;">
        <h1>✅ Регистрация успешна!</h1>
        <p>Добро пожаловать, <strong>$user_name</strong>!</p>
        <p>Вы автоматически вошли в систему.</p>
        <p><a href="../index.html" class="btn">Перейти на главную</a></p>
    </main>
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
    <title>Регистрация - TicketHub</title>
    <link rel="stylesheet" href="../css/style.css">
</head>
<body>
    <header class="header">
        <a href="../index.html" class="logo">TicketHub</a>
        <nav>
            <a href="../index.html">Главная</a>
            <a href="login.cgi">Вход</a>
        </nav>
    </header>

    <main style="padding: 6rem 5%; max-width: 500px; margin: 0 auto;">
        <h1>📝 Регистрация нового пользователя</h1>
        
        <form action="register.cgi" method="POST">
            <input type="hidden" name="action" value="register">
            <div class="form-group">
                <label>Имя (необязательно)</label>
                <input type="text" name="name" placeholder="Иван Иванов">
            </div>
            <div class="form-group">
                <label>Email</label>
                <input type="email" name="email" placeholder="user\@example.com" required>
            </div>
            <div class="form-group">
                <label>Пароль</label>
                <input type="password" name="password" placeholder="••••••" required minlength="4">
            </div>
            <button class="btn" type="submit" style="width: 100%;">Зарегистрироваться</button>
        </form>

        <p style="text-align: center; margin-top: 2rem; color: var(--text-muted);">
            Уже есть аккаунт? <a href="login.cgi">Войти</a>
        </p>
        
        <p style="text-align: center; margin-top: 1rem;">
            <a href="../index.html" class="btn btn-secondary">← На главную</a>
        </p>
    </main>
</body>
</html>
HTML
