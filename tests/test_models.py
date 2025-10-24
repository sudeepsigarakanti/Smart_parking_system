from datetime import datetime, timedelta, timezone


def test_parking_session_calculate_cost():
    from app.models.parking import ParkingSession

    now = datetime.now(timezone.utc)
    entry = now - timedelta(hours=2, minutes=30)  # 2.5 hours
    exit = now

    session = ParkingSession(entry_time=entry, exit_time=exit)

    cost = session.calculate_cost(base_rate=5.0)
    # 2.5 * 5.0 = 12.5
    assert isinstance(cost, float)
    assert abs(cost - 12.5) < 0.01
