package TicketHub::User;
use Moose;

# Уникальный ID пользователя (из БД)
has 'id' => (
    is => 'ro',
    isa => 'Int',
);

# E-mail / логин
has 'email' => (
    is => 'rw',
    isa => 'Str',
    required => 1,
);

# Хэш пароля
has 'password_hash' => (
    is => 'rw',
    isa => 'Str',
    required => 1,
);

# Отображаемое имя
has 'name' => (
    is => 'rw',
    isa => 'Str',
);

# Роль
has 'role' => (
    is => 'rw',
    isa => 'Str',
    default => 'buyer',
);

# Время создания / последего логин 
has 'create_at' => (
    is => 'rw',
    isa => 'Str',
);

has 'last_login' => (
    is => 'rw',
    isa => 'Str',
);

# Методы проверки роли
sub is_buyer => {$_[0]->role eq 'buyer'}
sub is_manager => {$_[0]->role eq 'manager'}
sub is_admin => {$_[0]->role eq 'admin'}

# Методы авторизации
sub can_manage_events => {$_[0]->is_manager || $_[0]->is_admin}
sub can_manage_orders => {$_[0]->is_manager || $_[0]->is_admin}
sub can_manage_users => {$_[0]->is_admin}