import fastf1
import os
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np  # For regression

# Define cache directory
cache_dir = 'cache'
os.makedirs(cache_dir, exist_ok=True)
fastf1.Cache.enable_cache(cache_dir)

print(fastf1.Cache.get_cache_info())

# Load session
session = fastf1.get_session(2025, "Spanish Grand Prix", "R")
session.load()

# Get all laps
Laps = session.laps

# Define mapping
track_status_meanings = {
    1: 'Green',
    2: 'Yellow',
    3: 'SC',
    4: 'Red',
    5: 'VSC + SC'
}

# Add status description
Laps['TrackStatusDesc'] = Laps['TrackStatus'].map(track_status_meanings)

# Filter VER and PIA laps (remove SC/VSC)
VER_LAPS = Laps[
    (Laps['Driver'] == 'VER') &
    (Laps['IsAccurate'] == True) &
    (~Laps['TrackStatus'].isin([4, 5]))
]

PIA_LAPS = Laps[
    (Laps['Driver'] == 'PIA') &
    (Laps['IsAccurate'] == True) &
    (~Laps['TrackStatus'].isin([4, 5]))
]

# Build DataFrame for VER
df_ver = pd.DataFrame({
    "Driver": ["VER"] * len(VER_LAPS),
    "Lap_Number": VER_LAPS['LapNumber'],
    "Lap_Time": VER_LAPS['LapTime'].dt.total_seconds(),
    "Sector_1": VER_LAPS['Sector1Time'].dt.total_seconds(),
    "Sector_2": VER_LAPS['Sector2Time'].dt.total_seconds(),
    "Sector_3": VER_LAPS['Sector3Time'].dt.total_seconds(),
    "Compound": VER_LAPS['Compound'],
    "TyreAge": VER_LAPS['TyreLife'],
    "Stint": VER_LAPS['Stint'],
    "Pit_In_Time": VER_LAPS['PitInTime'].dt.total_seconds(),
    "Pit_Out_Time": VER_LAPS['PitOutTime'].dt.total_seconds(),
    "Track_Status": VER_LAPS['TrackStatus'],
    "Track_Status_Desc": VER_LAPS['TrackStatusDesc']
})

try:
    df_ver.to_csv("VER_times.csv", index=False)
    print("VER file made")
except Exception as e:
    print(f"VER file not made: {e}")

# Build DataFrame for PIA
df_pia = pd.DataFrame({
    "Driver": ["PIA"] * len(PIA_LAPS),
    "Lap_Number": PIA_LAPS['LapNumber'],
    "Lap_Time": PIA_LAPS['LapTime'].dt.total_seconds(),
    "Sector_1": PIA_LAPS['Sector1Time'].dt.total_seconds(),
    "Sector_2": PIA_LAPS['Sector2Time'].dt.total_seconds(),
    "Sector_3": PIA_LAPS['Sector3Time'].dt.total_seconds(),
    "Compound": PIA_LAPS['Compound'],
    "TyreAge": PIA_LAPS['TyreLife'],
    "Stint": PIA_LAPS['Stint'],
    "Pit_In_Time": PIA_LAPS['PitInTime'].dt.total_seconds(),
    "Pit_Out_Time": PIA_LAPS['PitOutTime'].dt.total_seconds(),
    "Track_Status": PIA_LAPS['TrackStatus'],
    "Track_Status_Desc": PIA_LAPS['TrackStatusDesc']
})

try:
    df_pia.to_csv("PIA_times.csv", index=False)
    print("PIA file made")
except Exception as e:
    print(f"PIA file not made: {e}")

# ----------------
# VER Plot with Regression Line
# ----------------
plt.figure(figsize=(10, 6))
for compound in df_ver['Compound'].dropna().unique():
    comp_data = df_ver[df_ver['Compound'] == compound]
    plt.plot(
        comp_data['Lap_Number'],
        comp_data['Lap_Time'],
        marker='o',
        label=f"VER - {compound}"
    )

    # Add regression line
    if len(comp_data) > 1:  # At least 2 points needed
        z = np.polyfit(comp_data['Lap_Number'], comp_data['Lap_Time'], 1)
        p = np.poly1d(z)
        plt.plot(comp_data['Lap_Number'], p(comp_data['Lap_Number']),
                 linestyle='--', label=f"VER - {compound} Trend")

plt.xlabel('Lap Number')
plt.ylabel('Lap Time (seconds)')
plt.title('Tyre Degradation: VER')
plt.legend()
plt.grid(True)
plt.show()

# ----------------
# PIA Plot with Regression Line
# ----------------
plt.figure(figsize=(10, 6))
for compound in df_pia['Compound'].dropna().unique():
    comp_data = df_pia[df_pia['Compound'] == compound]
    plt.plot(
        comp_data['Lap_Number'],
        comp_data['Lap_Time'],
        marker='o',
        label=f"PIA - {compound}"
    )

    # Add regression line
    if len(comp_data) > 1:
        z = np.polyfit(comp_data['Lap_Number'], comp_data['Lap_Time'], 1)
        p = np.poly1d(z)
        plt.plot(comp_data['Lap_Number'], p(comp_data['Lap_Number']),
                 linestyle='--', label=f"PIA - {compound} Trend")

plt.xlabel('Lap Number')
plt.ylabel('Lap Time (seconds)')
plt.title('Tyre Degradation: PIA')
plt.legend()
plt.grid(True)
plt.show()
