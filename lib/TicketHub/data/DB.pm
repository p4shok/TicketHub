package TicketHub::data::DB;
use Moose;
use DB_File;
use Storable qw(freeze thaw);
use Fcntl qw(O_CREAT O_RDWR);  # ← правильно!

has 'data_dir' => (
    is      => 'ro',
    isa     => 'Str',
    default => 'data',
);

sub get_user {
    my ($self, $user_id) = @_;  # ← $user_id
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREAT, 0644 or  # ← O_CREAT
        die "Cannot open users.db: $!";
    my $raw = $users{$user_id} or return undef;  # ← $user_id
    untie %users;
    return thaw($raw);
}

sub save_user {
    my ($self, $user) = @_;
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open users.db: $!";
    $users{ $user->id } = freeze($user);
    untie %users;
}

sub get_events {
    my ($self) = @_;
    my %events;
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open events.db: $!";
    my @events;
    while (my ($id, $raw) = each %events) {
        push @events, thaw($raw);
    }
    untie %events;
    return \@events;
}

sub save_event {
    my ($self, $event) = @_;
    my %events;
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open events.db: $!";
    $events{ $event->id } = freeze($event);
    untie %events;
}

sub get_orders {
    my ($self) = @_;
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open orders.db: $!";
    my @orders;
    while (my ($id, $raw) = each %orders) {
        push @orders, thaw($raw);
    }
    untie %orders;
    return \@orders;
}

sub save_order {
    my ($self, $order) = @_;
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open orders.db: $!";
    $orders{ $order->id } = freeze($order);
    untie %orders;
}

1;