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
    my ($self, $user_id) = @_;
    # Убеждаемся, что пакет загружен
    eval { require TicketHub::User; };
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open users.db: $!";
    my $raw = $users{$user_id} or return undef;
    untie %users;
    my $user = thaw($raw);
    return $user if $user && ref($user) eq 'TicketHub::User';
    return undef;
}

sub get_user_by_email {
    my ($self, $email) = @_;
    # Убеждаемся, что пакет загружен
    eval { require TicketHub::User; };
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open users.db: $!";
    while (my ($id, $raw) = each %users) {
        my $user = thaw($raw);
        if ($user && ref($user) eq 'TicketHub::User' && $user->can('email') && $user->email eq $email) {
            untie %users;
            return $user;
        }
    }
    untie %users;
    return undef;
}

sub get_next_user_id {
    my ($self) = @_;
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open users.db: $!";
    my $max_id = 0;
    for my $id (keys %users) {
        $max_id = $id if $id > $max_id;
    }
    untie %users;
    return $max_id + 1;
}

sub get_next_event_id {
    my ($self) = @_;
    my %events;
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open events.db: $!";
    my $max_id = 0;
    for my $id (keys %events) {
        $max_id = $id if $id > $max_id;
    }
    untie %events;
    return $max_id + 1;
}

sub get_next_order_id {
    my ($self) = @_;
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open orders.db: $!";
    my $max_id = 0;
    for my $id (keys %orders) {
        $max_id = $id if $id > $max_id;
    }
    untie %orders;
    return $max_id + 1;
}

sub save_user {
    my ($self, $user) = @_;
    my %users;
    tie %users, 'DB_File', $self->data_dir . '/users.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open users.db: $!";
    $users{ $user->id } = freeze($user);
    untie %users;
}

sub get_event {
    my ($self, $event_id) = @_;
    # Убеждаемся, что пакет загружен
    eval { require TicketHub::Event; };
    my %events;
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open events.db: $!";
    my $raw = $events{$event_id} or return undef;
    untie %events;
    my $event = thaw($raw);
    return $event if $event && ref($event) eq 'TicketHub::Event';
    return undef;
}

sub get_events {
    my ($self) = @_;
    # Убеждаемся, что пакет загружен
    eval { require TicketHub::Event; };
    my %events;
    tie %events, 'DB_File', $self->data_dir . '/events.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open events.db: $!";
    my @events;
    while (my ($id, $raw) = each %events) {
        my $event = thaw($raw);
        # Убеждаемся, что объект правильно загружен
        if ($event && ref($event) eq 'TicketHub::Event') {
            push @events, $event;
        }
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

sub get_order {
    my ($self, $order_id) = @_;
    # Убеждаемся, что пакет загружен
    eval { require TicketHub::Order; };
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open orders.db: $!";
    my $raw = $orders{$order_id} or return undef;
    untie %orders;
    my $order = thaw($raw);
    return $order if $order && ref($order) eq 'TicketHub::Order';
    return undef;
}

sub get_orders {
    my ($self) = @_;
    # Убеждаемся, что пакеты загружены
    eval { require TicketHub::Order; };
    my %orders;
    tie %orders, 'DB_File', $self->data_dir . '/orders.db', O_RDWR|O_CREAT, 0644 or
        die "Cannot open orders.db: $!";
    my @orders;
    while (my ($id, $raw) = each %orders) {
        my $order = thaw($raw);
        if ($order && ref($order) eq 'TicketHub::Order') {
            push @orders, $order;
        }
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