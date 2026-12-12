"""Pulse Sensing: Jannah Maguire"""
import numpy as np 
import matplotlib.pyplot as plt
from scipy.signal import find_peaks as scipy_find_peaks

# Create a helper function that determines a functional max amplitude
def find_max_amplitude(signal: list):
    """Helper function to account for any potential unrealistic fluctations due to exteneral light/finger movement"""
    signal_checker = []
    maxim = max(signal)
    minim = min(signal)
    if maxim > minim + 150:
        while maxim > minim + 150:
            signal.remove(maxim)
            maxim = max(signal)
        return maxim
    else:
        return maxim


# Create a helper function remove_data_noise with an input of a peak_times list
def remove_data_noise(peak_times_list):
    """Helper function to remove data noise due to real world slight fluctations"""
# Define cleaned list as just first value in peak_times_list
    cleaned_times = [peak_times_list[0]]
# Iterate through every entry in peak_times_list, starting at second entry to account for bounds
    for current_time in peak_times_list[1:]:
# Establish the previous time based on last entry
        previous_time = cleaned_times[-1]
# If the change in time is greater than or equal to 0.3 (heart rate not too fast), add the current data entry to the cleaned list 
        if ((current_time - previous_time) >= 0.3):
            cleaned_times.append(current_time)
# Otherwise do nothing 
        else:
            continue
# return the updated list
    return cleaned_times

# Create a function find_peaks with input parameters of the times and signals lists
def find_peaks(times: list, signal : list) -> list:
    """Function to find peaks within the signal. Takes input parameters of of signal list and time list. Determines the 
     max amplitude value then finds points that reach the beat threshold and are also higher than their local points. Adds
      the corresponding time and signal value of these peaks to lists. Returns a list of the peak times in seconds. """
    if len(times) < 3 or len(signal) < 3:
        return []
# Convert to signal and times to numpy array s
    times_array = np.asarray(times, dtype=float)
    signal_array = np.asarray(signal, dtype=float)
# Determine highest value in signal readings, name it a variable max_amplitude
    signal_copy = signal.copy()
    max_amplitude = find_max_amplitude(signal_copy)
# Create variable peak_threshold which equals percent*max_amplitude
    peak_threshold = 0.90 * max_amplitude
# use scipy_find_peaks to find the peak_indices 
    peak_indices, _ = scipy_find_peaks(signal_array, height=peak_threshold)
# Detetermine tghe times of the peaks from these indices
    peak_times = list(times_array[peak_indices] / 1000)
    cleaned_peak_times = remove_data_noise(peak_times)
    return cleaned_peak_times

# Create a function calculate_bpm with an input parameter of peak_times_list
def calculate_bpm(peak_times):
    """Takes in a list of peak times in s. Uses these values to determine the average time between each peak and uses this
    this calculate the average pulse rate in beats per minute. Returns this value of beats per minute."""
#   Create a list of time_intervals to be filled in
    time_intervals = []
#   For a number i = 1 to i = length of peak_times list
    for i in range(1,len(peak_times)):
# 	    time_change = (peak_times i entry minus peak_times i-1 entry)
        time_change = peak_times[i] - peak_times[i-1]
# 	    Add this value this value of time_change to a the time_interval list 
        time_intervals.append(time_change)
#   Create a variable average_time_change which is the average of all values in the time_change list 
    average_time_change = sum(time_intervals)/len(time_intervals)
#   Create a variable beats_per_minute which is equal to 60 divided by average_time_change
    beats_per_minute = 60/average_time_change
#   Return beats_per_minute
    return beats_per_minute

def plot_data(time_list, signal_list):
    """Takes in a time and signal list and plots the raw data."""
    fig, axs = plt.subplots()
    axs.plot(time_list, signal_list)
    axs.set_ylabel("Signal (bits)")
    axs.set_xlabel("Time (ms)")
    axs.set_title("Signal vs. Time")

    times_array_4plot = np.asarray(time_list, dtype=float)
    signal_array_4plot = np.asarray(signal_list, dtype=float)
    # Determine highest value in signal readings, name it a variable max_amplitude
    signal_list_copy = signal_list.copy()
    max_amplitude = find_max_amplitude(signal_list_copy)
    # Create variable peak_threshold which equals percent*max_amplitude
    peak_threshold = 0.90 * max_amplitude
    # find min distance 
    avg_time_change = float(np.median(np.diff(times_array_4plot))) / 1000.0
    # min distance of about 0.3 to remove noisy data
    if avg_time_change > 0:
        min_distance = (max(1, int(round(0.3 / avg_time_change))))
    else:
        min_distance = 1

    # use scipy_find_peaks to find the peak_indices 
    peak_indices, _ = scipy_find_peaks(signal_list, height=peak_threshold, distance = min_distance)
    # Detetermine tghe times of the peaks from these indices
    peaks_4_plot = list(signal_array_4plot[peak_indices])
    times_4_plot = list(times_array_4plot[peak_indices])
    axs.plot(times_4_plot, peaks_4_plot, "o")

    fig = axs.figure
    return fig

    


def main():
    """Main function to run the program, plot raw data, and print calculated bpm with collected data."""
    times = []
    pulse_readings = []
    with open("arduino_pulse_data.csv") as data:
        for line in data.readlines()[1:]:
            line_split = line.split(",")
            time = float(line_split[0])
            pulse_reading = float(line_split[1].strip())
            times.append(time)
            pulse_readings.append(pulse_reading)
    times_raw = times.copy()
    pulse_readings_raw = pulse_readings.copy()

    peaks = find_peaks(times, pulse_readings)
    bpm = calculate_bpm(peaks)
    print(bpm)

    plot_data(times_raw,pulse_readings_raw)


if __name__ == "__main__":
    main()