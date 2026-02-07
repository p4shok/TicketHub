package TicketHub::DB;
use Moose;
use DB_File;
use Storable qw(freeze thaw);
use Fcntl qw(O_CREATE O_RDWR);

has 'data_dir' => (
    is => 'ro',
    isa => 'Str',
    default => 'data',
);

sub get_user {
    my ($self, $get_user_id) = @_;
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREATE, 0644 or
        die "Cannot open users.db: $!";
    my $raw = $users{$user_id} or return undef;
    untie %users;
    return thaw($raw);
}

sub save_user {
    my ($self, $user) = @_;
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREATE, 0644 or
        die "Cannot open users.db: $!";
    $users{ $user->id } = freeze($user);
    untie %users;
}

sub get_events {
    my $self = @_;
    my %events;
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREATE, 0644 or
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
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREATE, 0644 or
        die "Cannot open events.db: $!";
    $events{ $event->id } = freeze($raw);
    untie %events;
}

sub get_orders {
    my $self = @_;
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREATE, 0644 or
        die "Cannot open orders.db: $!";
    while(my ($id, $raw) = each %orders) {
        push @orders, thaw($raw);
    }
    untie %orders;
    return \@orders;
}

sub save_order {
    my ($self, $order) = @_;
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREATE, 0644 or
        die "Cannot open orders.db: $!";
    $orders{ $order->id } = freeze($raw);
    untie %orders;
}