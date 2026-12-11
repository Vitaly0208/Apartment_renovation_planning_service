def test_saved_room_and_estimate_relation(room, estimate, customer, owner):
    room.refresh_from_db()
    estimate.refresh_from_db()
    assert (room.name, room.length, room.width, room.height) == ("Кухня", 4, 3, 2)
    assert str(room) == room.name
    assert estimate.room == room
    assert estimate.user == customer
    assert estimate.owner == owner
    assert list(room.estimates.all()) == [estimate]
