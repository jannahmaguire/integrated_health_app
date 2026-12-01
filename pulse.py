
st.title("🎈 My new app")
st.write(
    "Let's start building! For help and inspiration, head over to [docs.streamlit.io](https://docs.streamlit.io/)."
)

import numpy as np 
import matplotlib.pyplot as plt

st.title("Health App")


# Create a helper function that determines a functional max amplitude
def find_max_amplitude(signal: list):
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
# Iterate from the second entry in the list to the last one
    for i in range(1,len(peak_times_list)):
# Establish the current time based on current entry
        current_time = peak_times_list[i]
# Establish the previous time based on the prior entry
        previous_time = peak_times_list[i-1]
# If the change in time is less than 0.3 (heart rate too fast), remove the current data entry from the list 
        if ((current_time - previous_time) < 0.3):
            peak_times_list.pop(i)
# Otherwise do nothing 
        else:
            continue
# return the updated list
    return peak_times_list

# Create a function find_peaks with input parameters of the times and signals lists
def find_peaks(times: list, signal : list) -> list:
# Create a list called peak_points
    peak_points = []
    peak_times = []
# Determine highest value in signal readings, name it a variable max_amplitude
    max_amplitude = find_max_amplitude(signal)
# Create variable peak_threshold which equals percent*max_amplitude
    peak_threshold = 0.90 * max_amplitude
# For a number i = 1 to i = the length of signal list (exclusive)
    for i in range(1, len(signal)-1):
# 		If the current signal entry is greater than the previous signal entry and upcoming
#       signal entry and if this leading entry is equal to or greater than peak_threshold
        if ((signal[i] > signal[i-1]) and (signal[i] > signal[i+1]) and (signal[i] >= peak_threshold)):
#           Add the corresponding time point to the peak_times list, divide by 1000 to convert to seconds
            current_time = times[i]/1000
            peak_times.append(times[i]/1000)
#       Else, do nothing and move onto next iteration of i
        else:
            continue
        peak_times = remove_data_noise(peak_times)
    return peak_times
# Return peak_times list 


# Create a function calculate_bpm with an input parameter of peak_times_list
def calculate_bpm(peak_times):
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
    fig, axs = plt.subplots()
    axs.plot(time_list, signal_list)
    axs.set_ylabel("Signal (bits)")
    axs.set_xlabel("Time (ms)")
    axs.set_title("Signal vs. Time")

    peaks_4_plot = []
    times_4_plot = [] 
    for i in range(1, len(signal_list)-1):
    # 		If the current signal entry is greater than the previous signal entry and upcoming
    #       signal entry and if this leading entry is equal to or greater than peak_threshold
        if ((signal_list[i] > signal_list[i-1]) and (signal_list[i] > signal_list[i+1]) and (signal_list[i] >= 0.9*max(signal_list))):
    #           Add the corresponding time point to the peak_times list, divide by 1000 to convert to seconds
            times_4_plot.append(time_list[i])
            peaks_4_plot.append(signal_list[i])
    axs.plot(times_4_plot, peaks_4_plot, "o")
    
    plt.show()

uploaded_file = st.file_uploader(
    "Upload pulse CSV file (time_ms, signal)", type=["csv"]
)

times = []
pulse_readings = []
with open("uploaded_file") as data:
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
st.write(bpm)

plot_data(times_raw,pulse_readings_raw)