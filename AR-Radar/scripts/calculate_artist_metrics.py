
import pandas as pd
from pathlib import Path

# Define project paths
ROOT = Path(__file__).resolve().parents[1]

input_file = ROOT / "data" / "raw" / "artist_snapshots.csv"
output_file = ROOT / "data" / "processed" / "artist_metrics.csv"

# Load collected data
df = pd.read_csv(input_file)

# Convert dates
df["snapshot_date"] = pd.to_datetime(df["snapshot_date"])

# Sort observations by artist and date
df = df.sort_values(
    ["artist_id", "snapshot_date"]
)

grouped = df.groupby("artist_id")

# Calculate days between observations
df["days_elapsed"] = grouped["snapshot_date"].diff().dt.days

# Calculate listener gain
df["listener_gain"] = grouped[
    "cumulative_unique_listeners"
].diff()

# Calculate listener growth
previous_listeners = grouped[
    "cumulative_unique_listeners"
].shift(1)

df["listener_growth_pct"] = (
    df["listener_gain"]
    / previous_listeners.where(previous_listeners > 0)
) * 100

# Calculate listening activity between observations
df["period_listens"] = grouped[
    "cumulative_listens"
].diff()

# Identify comparable seven-day observations
df["weekly_listens"] = df["period_listens"].where(
    (df["days_elapsed"] == 7) &
    (df["period_listens"] >= 0)
)

# Calculate weekly listening activity growth
previous_week = df.groupby(
    "artist_id"
)["weekly_listens"].shift(1)

df["weekly_activity_growth_pct"] = (
    (df["weekly_listens"] - previous_week)
    / previous_week.where(previous_week > 0)
) * 100

# Calculate cumulative listens per unique listener
df["listens_per_listener"] = (
    df["cumulative_listens"]
    / df["cumulative_unique_listeners"].where(
        df["cumulative_unique_listeners"] > 0
    )
)

# Round numeric values
df = df.round(2)

# Save processed data
output_file.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_file, index=False)

print(df.to_string(index=False))
print("\nArtist metrics successfully calculated.")
