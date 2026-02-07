package TicketHub::Event;
use Moose;

has 'id' => (
    is => 'ro',
    isa => 'Int',
);

has 'title' => (
    is => 'rw',
    isa => 'Str',
    required => 1,
);

has 'description' => (
    is => 'rw',
    isa => 'Str',
);

has 'category' => (
    is => 'rw',
    isa => 'Str',
    default => 'general',
);

has 'venue' => (
    is => 'rw',
    isa => 'Str',
    required => 1,
);

has 'performers' => (
    is => 'rw',
    isa => 'Str',
);

has 'start_time' => (
    is => 'rw',
    isa => 'Str',
    required => 1,
);

has 'end_time' => (
    is => 'rw',
    isa => 'Str',
);

has 'base_price' => (
    is => 'rw',
    isa => 'Num',
    default => 0,
);

has 'is_published' => (
    is => 'rw',
    isa => 'Bool',
    default => 0,
);

sub publish {
    my ($self) = @_;
    $self->is_published(1);
}

sub unpublish {
    my ($self) = @_;
    $self->is_published(0);
}

sub display_title {
    my ($self) = @_;
    return $self->title . '@' . $self->venue;
}

1;