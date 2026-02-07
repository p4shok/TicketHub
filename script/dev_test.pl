#!/usr/bin/env perl
use strict;
use warnings;

use FindBin qw($Bin);
use lib "$Bin/../lib";

use TicketHub::User;
use TicketHub::Event;
use TicketHub::Order;
use TicketHub::OrderItem;
use TicketHub::data::DB;

print "=== TicketHub dev test ===\n\n";

# --- Test User ---

my $user = TicketHub::User->new(
    id            => 1,
    email         => 'alice@example.com',
    password_hash => 'hashed-password',
    name          => 'Alice',
    role          => 'buyer',
    created_at    => '2026-02-07 00:30:00',
);

print "[User]\n";
print "id          = ", $user->id, "\n";
print "email       = ", $user->email, "\n";
print "name        = ", ($user->name // '<undef>'), "\n";
print "role        = ", $user->role, "\n";
print "is_buyer    = ", ($user->is_buyer   ? 'yes' : 'no'), "\n";
print "is_manager  = ", ($user->is_manager ? 'yes' : 'no'), "\n";
print "is_admin    = ", ($user->is_admin   ? 'yes' : 'no'), "\n";
print "\n";

# -- Test Event ---

my $event = TicketHub::Event->new(
    id          => 10,
    title       => 'Лебединое озеро',
    description => 'Классический балет',
    category    => 'ballet',
    venue       => 'Большой театр',
    performers  => 'Труппа Большого театра',
    start_time  => '2026-03-01 19:00:00',
    end_time    => '2026-03-01 22:00:00',
    base_price  => 2500,
);

print "[Event]\n";
print "id           = ", $event->id, "\n";
print "title        = ", $event->title, "\n";
print "venue        = ", $event->venue, "\n";
print "display      = ", $event->display_title, "\n";
print "is_published = ", ($event->is_published ? 'yes' : 'no'), "\n";

$event->publish;
print "after publish, is_published = ", ($event->is_published ? 'yes' : 'no'), "\n";
print "\n";

# --- Test Order & OrderItem ---

my $order = TicketHub::Order->new(
    id         => 100,
    user_id    => $user->id,
    status     => 'draft',
    created_at => '2026-02-07 00:35:00',
);

print "[Order - before items]\n";
print "id           = ", ($order->id // '<undef>'), "\n";
print "user_id      = ", $order->user_id, "\n";
print "status       = ", $order->status, "\n";
print "total_amount = ", $order->total_amount, "\n";
print "items count  = ", scalar @{ $order->items }, "\n";
print "\n";

# add pos
my $item1 = $order->add_item(
    event_id   => $event->id,
    quantity   => 2,
    unit_price => 2500,
);

my $item2 = $order->add_item(
    event_id   => $event->id,
    quantity   => 1,
    unit_price => 3000,
);

print "[Order - after add_item]\n";
print "status       = ", $order->status, "\n";
print "items count  = ", scalar @{ $order->items }, "\n";
print "total_amount = ", $order->total_amount, "\n";
print "\n";

print "[Order items]\n";
for my $it (@{ $order->items }) {
    print "  item id      = ", ($it->id // '<undef>'), "\n";
    print "  event_id     = ", $it->event_id, "\n";
    print "  quantity     = ", $it->quantity, "\n";
    print "  unit_price   = ", $it->unit_price, "\n";
    print "  total_price  = ", $it->total_price, "\n";
    print "  ---\n";
}
print "\n";

# edit status
$order->mark_new;
print "after mark_new, status  = ", $order->status, "\n";
$order->mark_paid;
print "after mark_paid, status = ", $order->status, "\n";
print "is_draft? ", ($order->is_draft ? 'yes' : 'no'), "\n";

print "\n=== Done ===\n";

# в конце dev_test.pl добавь:
my $db = TicketHub::data::DB->new;

# сохраняем
$db->save_user($user);
$db->save_event($event);
$db->save_order($order);

print "=== Saved to DB files ===\n";

# читаем обратно
my $loaded_user = $db->get_user(1);
print "Loaded user email: ", $loaded_user->email, "\n";