
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Load processed artist metrics
df = pd.read_csv(
    ROOT / "data" / "processed" / "artist_metrics.csv"
)

# Select the latest observation for each artist
df = df.sort_values("snapshot_date")
latest = df.groupby("artist_id").tail(1)

# Create output folder
output = ROOT / "visualizations"
output.mkdir(exist_ok=True)

# Metrics to visualize
charts = [
    ("cumulative_listens",
     "Cumulative Listening Activity",
     "Total Listens"),

    ("cumulative_unique_listeners",
     "Unique Listener Comparison",
     "Unique Listeners"),

    ("listens_per_listener",
     "Cumulative Listens per Listener",
     "Listens per Listener")
]

# Generate charts
for metric, title, ylabel in charts:

    fig, ax = plt.subplots(figsize=(8, 5))

    bars = ax.bar(
        latest["artist_name"],
        latest[metric],
        color=["#7851A9", "#467599", "#D4A373"]
    )

    ax.set_title(title)
    ax.set_ylabel(ylabel)
    ax.set_xlabel("Artist")

    ax.bar_label(bars, fmt="%.2f")

    fig.tight_layout()

    fig.savefig(
        output / f"{metric}.png",
        dpi=300
    )

    plt.close(fig)

print("Artist visualizations successfully generated.")
