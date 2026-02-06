package TicketHub::OrderItem;
use Moose;

has 'id' => (
    is => 'ro',
    isa => 'Int',
);

has 'order_id' => (
    is => 'rw',
    isa => 'Int',
);

has 'event_id' => (
    is => 'rw',
    isa => 'Int',
    required => 1,
);

has 'quantity' => (
    is => 'rw',
    isa => 'Int',
    default => 1,
);

has 'unit_price' => (
    is => 'rw',
    isa => 'Num',
    default => 0,
);

sub total_price {
    my ($self) = @_;
    return $self->quantity * $self->unit_price;
}

1;