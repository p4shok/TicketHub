package TicketHub::Order;
use Moose;
use TicketHub::OrderItem;

has 'id' => (
    is  => 'ro',
    isa => 'Int',
);

has 'user_id' => (
    is       => 'rw',
    isa      => 'Int',
    required => 1,
);

has 'status' => (
    is      => 'rw',
    isa     => 'Str',
    default => 'draft',
);

has 'total_amount' => (
    is      => 'rw',
    isa     => 'Num',
    default => 0,
);

has 'created_at' => (
    is  => 'rw',
    isa => 'Str',
);

has 'updated_at' => (
    is  => 'rw',
    isa => 'Str',
);

has 'items' => (
    is      => 'rw',
    isa     => 'ArrayRef[TicketHub::OrderItem]',
    default => sub { [] },
);

sub add_item {
    my ($self, %args) = @_;

    my $item = TicketHub::OrderItem->new(
        order_id   => $self->id,
        event_id   => $args{event_id},
        quantity   => $args{quantity}   // 1,
        unit_price => $args{unit_price} // 0,
    );

    push @{ $self->items }, $item;
    $self->_recalc_total;
    return $item;
}

sub remove_item_by_id {
    my ($self, $item_id) = @_;
    my @items = @{ $self->items };
    @items = grep { !defined $_->id || $_->id != $item_id } @items;
    $self->items(\@items);
    $self->_recalc_total;
}

sub _recalc_total {
    my ($self) = @_;
    my $sum = 0;
    for my $item (@{ $self->items }) {
        $sum += $item->total_price;
    }
    $self->total_amount($sum);
}

sub mark_new       { $_[0]->status('new')       }
sub mark_paid      { $_[0]->status('paid')      }
sub mark_cancelled { $_[0]->status('cancelled') }
sub mark_completed { $_[0]->status('completed') }

sub is_draft { $_[0]->status eq 'draft' }

1;