
import requests
import pandas as pd
from datetime import datetime, timezone
from pathlib import Path

# Define project paths
ROOT = Path(__file__).resolve().parents[1]

artists_file = ROOT / "data" / "artists.csv"
output_file = ROOT / "data" / "raw" / "artist_snapshots.csv"

# Load artist master dataset
artists = pd.read_csv(artists_file)

# ListenBrainz API endpoint
url = "https://api.listenbrainz.org/1/popularity/artist"

payload = {
    "artist_mbids": artists["musicbrainz_id"].tolist()
}

# Request artist listening data
response = requests.post(
    url,
    json=payload,
    headers={"User-Agent": "AR-Radar/1.0 (nick.j.mezza@gmail.com)"},
    timeout=30
)

response.raise_for_status()

# Convert response into a DataFrame
df = pd.DataFrame(response.json())

# Rename columns
df = df.rename(columns={
    "artist_mbid": "musicbrainz_id",
    "total_listen_count": "cumulative_listens",
    "total_user_count": "cumulative_unique_listeners"
})

# Merge artist names and information
df = artists.merge(
    df,
    on="musicbrainz_id",
    how="left",
    validate="one_to_one"
)

# Add collection date and source
df["snapshot_date"] = datetime.now(
    timezone.utc
).date().isoformat()

df["source"] = "ListenBrainz"

# Preserve previous data
if output_file.exists():
    existing = pd.read_csv(output_file)

    df = pd.concat(
        [existing, df],
        ignore_index=True
    )

    df = df.drop_duplicates(
        subset=["musicbrainz_id", "snapshot_date"],
        keep="last"
    )

# Save results
output_file.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_file, index=False)

# Display results
print(df.to_string(index=False))
print("\nArtist data successfully collected.")
