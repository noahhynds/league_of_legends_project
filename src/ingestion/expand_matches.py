
# Expand match collection across the selected player cohort in batches,
# tracking download progress and avoiding redundant API requests.

# Imports
import pandas as pd
from pathlib import Path

from src.ingestion.riot_client import get_all_match_ids

from datetime import datetime, timezone
from src.ingestion.collection_manifest import save_collection_manifest
from src.ingestion.match_storage import (
    download_missing_matches,
    count_downloaded_matches,
    get_missing_match_ids
)


# Process a batch of cohort players within a specified collection window.
# Return True if no remaining players require collection, otherwise False.
def expand_matches(player_count: int = 3,
                   match_count: int | None = None,
                   start_time: int | None = None,
                   end_time: int | None = None) -> bool:

    # Load the fixed player cohort and extract player identifiers.
    file_path = Path("data/processed/player_cohort.csv")
    df = pd.read_csv(file_path)
    players = df["puuid"]

    # Locate the manifest containing previous collection progress.
    manifest = Path("data/processed/player_collection_status.csv")

    if manifest.exists():
        manifest_df = pd.read_csv(manifest)

        # Identify players whose collection is complete for the
        # exact requested start and end timestamps.
        completed_players = manifest_df[(manifest_df["is_complete"] == True) &
                                        (manifest_df["start_time"] == start_time) &
                                        (manifest_df["end_time"] == end_time)]["puuid"]

        # Exclude completed players to avoid repeating collection.
        players = players[~players.isin(completed_players)]

    # Signal that collection is complete if no remaining players exist.
    if players.empty:
        print("All cohort players have completed collection")
        return True

    print(f"Remaining players: {len(players)}")

    # Use a set to store unique match IDs across multiple players.
    all_match_ids = set()

    # Store each player's individual match history for completeness tracking.
    player_match_ids = {}

    # Retrieve complete match histories for the selected batch of players.
    for puuid in players[:player_count]:
        match_ids = get_all_match_ids(
            puuid,
            start_time=start_time,
            end_time=end_time)

        # Associate each player with their retrieved match IDs.
        player_match_ids[puuid] = match_ids

        # Combine match IDs while automatically removing duplicates
        # that occur when multiple cohort players share a match.
        all_match_ids.update(match_ids)

        print(f"Matches found: {len(match_ids)}")

    print(f"Total unique matches: {len(all_match_ids)}")

    # Convert the set into a consistently ordered list of match IDs.
    match_ids_sorted = sorted(all_match_ids)

    # Identify matches that have not already been downloaded.
    missing_ids = get_missing_match_ids(match_ids_sorted)

    print(f"Missing matches: {len(missing_ids)}")

    # Download up to the specified match limit.
    # If match_count is None, download all missing matches.
    download_missing_matches(missing_ids[:match_count])

    # Initialize a list to store updated player-level collection records.
    collection_records = []

    # Evaluate collection completeness independently for each player.
    for puuid, match_ids in player_match_ids.items():

        # Count the expected matches retrieved from the API.
        expected_matches = len(match_ids)

        # Count how many expected matches exist in local storage.
        downloaded_matches = count_downloaded_matches(match_ids)

        # Mark collection as complete when all expected files exist.
        is_complete = expected_matches == downloaded_matches

        # Create a collection record containing the player's progress
        # and the corresponding collection window.
        record = {
            "puuid": puuid,
            "expected_matches": expected_matches,
            "downloaded_matches": downloaded_matches,
            "is_complete": is_complete,
            "start_time": start_time,
            "end_time": end_time
        }

        # Add the player's collection record to the current batch.
        collection_records.append(record)

    # Persist the updated collection progress for future runs.
    save_collection_manifest(collection_records)

    # Indicate that a batch was processed and another completion check is needed.
    return False


# Execute a single collection batch when this script is run directly.
if __name__ == "__main__":

    # Define the collection window using UTC Unix timestamps in seconds.
    start_time = int(datetime(2026, 9, 1, tzinfo=timezone.utc).timestamp())
    end_time = int(datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp())

    # Process up to three players and download up to 50 missing matches.
    expand_matches(
        player_count=3,
        match_count=50,
        start_time=start_time,
        end_time=end_time
    )