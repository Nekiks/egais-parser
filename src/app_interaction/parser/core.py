
from src.app_interaction.page_objects.trips_list_page import TripsListPage
from src.app_interaction.page_objects.trip_page import TripPage

def parse_all_trips(truck_number):
    trips_list_p = TripsListPage()
    trip_p = TripPage()

    