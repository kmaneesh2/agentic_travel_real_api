from travel_mesh.common.models import TripRequest

def test_trip_request_defaults():
    req = TripRequest(origin="PHX", destination="LHR", departure_date="2026-06-10")
    assert req.adults == 1
