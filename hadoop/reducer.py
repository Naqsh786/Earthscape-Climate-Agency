# Hadoop Streaming Reducer for EarthScape Climate Data. Reads sorted key-value pairs
# from standard input (sys.stdin). Aggregates temperature (avg, min, max), rainfall
# (sum, avg), and CO2 (avg) per (region, year_month). Emi

import sys

def reduce_climate_records():
    current_key = None
    temp_sum = 0.0
    temp_min = float("inf")
    temp_max = float("-inf")
    rain_sum = 0.0
    co2_sum = 0.0
    record_count = 0

    # Print header for aggregated output
    print("region,year_month,avg_temp,min_temp,max_temp,total_rain,avg_rain,avg_co2,record_count")

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue

        parts = line.split("\t")
        if len(parts) != 2:
            continue

        key, val_str = parts[0], parts[1]
        val_parts = val_str.split(",")
        if len(val_parts) != 4:
            continue

        try:
            temp = float(val_parts[0])
            rain = float(val_parts[1])
            co2 = float(val_parts[2])
            cnt = int(val_parts[3])
        except ValueError:
            continue

        if current_key == key:
            temp_sum += temp
            temp_min = min(temp_min, temp)
            temp_max = max(temp_max, temp)
            rain_sum += rain
            co2_sum += co2
            record_count += cnt
        else:
            if current_key is not None and record_count > 0:
                region, ym = current_key.split("#", 1)
                avg_t = temp_sum / record_count
                avg_r = rain_sum / record_count
                avg_c = co2_sum / record_count
                print(f"{region},{ym},{avg_t:.2f},{temp_min:.2f},{temp_max:.2f},{rain_sum:.2f},{avg_r:.2f},{avg_c:.2f},{record_count}")

            # Reset state for next key
            current_key = key
            temp_sum = temp
            temp_min = temp
            temp_max = temp
            rain_sum = rain
            co2_sum = co2
            record_count = cnt

    # Output final key
    if current_key is not None and record_count > 0:
        region, ym = current_key.split("#", 1)
        avg_t = temp_sum / record_count
        avg_r = rain_sum / record_count
        avg_c = co2_sum / record_count
        print(f"{region},{ym},{avg_t:.2f},{temp_min:.2f},{temp_max:.2f},{rain_sum:.2f},{avg_r:.2f},{avg_c:.2f},{record_count}")

if __name__ == "__main__":
    reduce_climate_records()

