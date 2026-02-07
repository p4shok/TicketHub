#!/usr/bin/env perl
use strict;
use warnings;
use utf8;

use FindBin qw($Bin);
use lib "$Bin/../lib";

use TicketHub::data::DB;
use TicketHub::User;

print "=== Создание пользователей TicketHub ===\n\n";

my $db = TicketHub::data::DB->new(data_dir => "$Bin/../data");

# Создаём администратора
my $admin_id = $db->get_next_user_id();
my $admin = TicketHub::User->new(
    id => $admin_id,
    email => 'admin@tickethub.local',
    password_hash => 'admin123',
    name => 'Администратор',
    role => 'admin',
    create_at => scalar localtime(time),
);
$db->save_user($admin);
print "✅ Администратор создан:\n";
print "   Email: admin\@tickethub.local\n";
print "   Пароль: admin123\n";
print "   ID: $admin_id\n\n";

# Создаём менеджера
my $manager_id = $db->get_next_user_id();
my $manager = TicketHub::User->new(
    id => $manager_id,
    email => 'manager@tickethub.local',
    password_hash => 'manager123',
    name => 'Менеджер',
    role => 'manager',
    create_at => scalar localtime(time),
);
$db->save_user($manager);
print "✅ Менеджер создан:\n";
print "   Email: manager\@tickethub.local\n";
print "   Пароль: manager123\n";
print "   ID: $manager_id\n\n";

# Создаём тестового покупателя
my $buyer_id = $db->get_next_user_id();
my $buyer = TicketHub::User->new(
    id => $buyer_id,
    email => 'buyer@tickethub.local',
    password_hash => 'buyer123',
    name => 'Тестовый покупатель',
    role => 'buyer',
    create_at => scalar localtime(time),
);
$db->save_user($buyer);
print "✅ Покупатель создан:\n";
print "   Email: buyer\@tickethub.local\n";
print "   Пароль: buyer123\n";
print "   ID: $buyer_id\n\n";

print "=== Готово! ===\n";
print "Теперь вы можете войти в систему с любым из этих аккаунтов.\n";
