#GPS route analysis for the Health App project.

#Loads GPS data collected by the Arduino

import math
import sys
import matplotlib.pyplot as plt


# Haversine Distance Function

# 1. Create a function haversine_distance with inputs
# lat1, lon1, lat2, and lon2.
def haversine_distance(lat1, lon1, lat2, lon2):

    # 2. Convert all four coordinates from degrees to radians.
    lat1 = math.radians(lat1)
    lon1 = math.radians(lon1)
    lat2 = math.radians(lat2)
    lon2 = math.radians(lon2)

    # 3. Set the Earth's radius equal to 6371000 meters.
    earth_radius = 6371000

    # 4. Calculate the difference between the latitudes.
    delta_lat = lat2 - lat1

    # 5. Calculate the difference between the longitudes.
    delta_lon = lon2 - lon1

    # 6. Calculate the Haversine formula.
    a = (math.sin(delta_lat / 2) ** 2
         + math.cos(lat1) * math.cos(lat2)
         * math.sin(delta_lon / 2) ** 2)

    # 7. Calculate c using the arcsine of the square root of a.
    a = min(1.0, max(0.0, a))
    c = 2 * math.asin(math.sqrt(a))

    # 8. Calculate and return the distance in meters.
    distance = earth_radius * c
    return distance


# Helper Function: Calculate Average Speed

# 1. Create a function calculate_average_speed.
def calculate_average_speed(distance, time_elapsed):

    # 2. If time_elapsed is zero or negative, return 0.
    if time_elapsed <= 0:
        return 0

    # 3. Return distance divided by time_elapsed.
    return distance / time_elapsed


# Total Distance Function

# 1. Create a function total_distance with input parameter route.
def total_distance(route):

    # 2. Set sum_distance equal to 0.
    sum_distance = 0

    # 3. Loop through the route starting at the second point.
    for i in range(1, len(route)):

        # 4. Get the previous latitude and longitude.
        lat_prev = route[i-1][0]
        lon_prev = route[i-1][1]

        # 5. Get the current latitude and longitude.
        lat_curr = route[i][0]
        lon_curr = route[i][1]

        # 6. Calculate the distance between the two points.
        segment_distance = haversine_distance(
            lat_prev, lon_prev, lat_curr, lon_curr
        )

        # 7. Add the segment distance to the total.
        sum_distance += segment_distance

    # 8. Return the total distance.
    return sum_distance


# Helper Function: Load GPS Data

# 1. Create a function load_route that accepts a filename.
def load_route(filename):

    # 2. Create an empty list to store GPS coordinates.
    route = []

    # 3. Open the text file containing Arduino GPS readings.
    with open(filename, "r") as file:

        # 4. Read each line in the file.
        for line in file:

            # 5. Remove unnecessary spaces.
            line = line.strip()

            # 6. Skip blank lines and Arduino status messages.
            if not line or line.startswith("#"):
                continue

            # 7. Split the line into latitude, longitude, and time.
            parts = line.split(",")

            try:
                lat = float(parts[0])
                lon = float(parts[1])
                seconds = float(parts[2])

                # 8. Check that the GPS coordinates are valid.
                if not (-90 <= lat <= 90 and -180 <= lon <= 180):
                    continue

                if not math.isfinite(seconds) or seconds < 0:
                    continue

                # 9. Add the GPS reading to the route.
                route.append((lat, lon, seconds))

            except (ValueError, IndexError):
                # Skip lines that do not contain valid GPS data.
                continue

    # 10. Check that at least two GPS readings were collected.
    if len(route) < 2:
        raise ValueError("Not enough valid GPS readings.")

    # 11. Adjust timestamps so the first reading starts at zero.
    # Also account for GPS time resetting at midnight.
    adjusted_route = []
    day_offset = 0
    previous_time = None

    for lat, lon, seconds in route:

        if previous_time is not None and seconds + day_offset < previous_time:
            day_offset += 86400

        seconds += day_offset
        previous_time = seconds

        adjusted_route.append((lat, lon, seconds))

    first_time = adjusted_route[0][2]

    route = [
        (lat, lon, seconds - first_time)
        for lat, lon, seconds in adjusted_route
    ]

    return route


# Helper Function: Plot GPS Route

# 1. Create a function plot_route that accepts a route.
def plot_route(route):

    # 2. Create lists containing latitude and longitude.
    latitudes = [point[0] for point in route]
    longitudes = [point[1] for point in route]

    # 3. Create a plot showing longitude versus latitude.
    plt.figure(figsize=(8, 6))
    plt.plot(longitudes, latitudes, "-o", label="Walking Route")

    # 4. Mark the starting point in green.
    plt.scatter(longitudes[0], latitudes[0],
                color="green", label="Start")

    # 5. Mark the ending point in red.
    plt.scatter(longitudes[-1], latitudes[-1],
                color="red", label="End")

    # 6. Add labels, title, grid, and legend.
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    plt.title("GPS Walking Route")
    plt.grid(True)
    plt.legend()

    # 7. Save and display the plot.
    plt.savefig("route_plot.png")
    plt.show()


# Main Function

# 1. Create a function main.
def main():

    # 2. Check that a route filename was provided.
    if len(sys.argv) < 2:
        print("Usage: python gps.py routes/dorm_lap.txt")
        return

    try:
        # 3. Load the recorded GPS route.
        route = load_route(sys.argv[1])

        # 4. Calculate total distance.
        distance = total_distance(route)

        # 5. Calculate total elapsed time.
        time_elapsed = route[-1][2] - route[0][2]

        # 6. Calculate average speed.
        average_speed = calculate_average_speed(
            distance, time_elapsed
        )

        # 7. Print total distance and average speed.
        print("Total Distance:", round(distance, 2), "meters")
        print("Elapsed Time:", round(time_elapsed, 2), "seconds")
        print("Average Speed:", round(average_speed, 2), "m/s")

        # 8. Plot the GPS route.
        plot_route(route)

    except (ValueError, OSError) as error:
        print("Error:", error)


# Run the main function.
if __name__ == "__main__":
    main()
