
# Manage raw match storage and track downloaded and missing match files.

# Imports
import json
from pathlib import Path
from src.ingestion.riot_client import get_match_details


# Save match data as a JSON file using an atomic file replacement.
def save_match(match_id: str, match_data: dict):

    # Define the raw data directory and create it if it does not exist.
    output_dir = Path("data/raw")
    output_dir.mkdir(parents=True, exist_ok=True)

    # Define the final JSON path and temporary file path.
    output_path = output_dir / f"{match_id}.json"
    temp_path = output_dir / f"{match_id}.tmp"

    # Write to a temporary file to avoid leaving incomplete JSON files
    # if the collection process is interrupted.
    with open(temp_path, "w") as file:
        json.dump(match_data, file, indent=4)

    # Replace the final file only after the temporary write is complete.
    temp_path.replace(output_path)


# Download and save matches that are not already stored locally.
def download_missing_matches(match_ids: list[str]):
    output_dir = Path("data/raw")

    # Iterate through the requested match identifiers.
    for match_id in match_ids:
        output_path = output_dir / f"{match_id}.json"

        # Only request match details if the file does not already exist.
        if not output_path.exists():
            match_data = get_match_details(match_id)
            save_match(match_id, match_data)
            print(f"Successfully saved: {match_id}")

        else:
            # Skip existing files to avoid redundant API requests.
            print(f"Match already saved: {match_id}")


# Count how many requested match IDs have corresponding local JSON files.
def count_downloaded_matches(match_ids: list[str]):
    output_dir = Path("data/raw")
    downloaded_count = 0

    # Check whether each requested match is stored locally.
    for match_id in match_ids:
        output_path = output_dir / f"{match_id}.json"

        # Increment the count for each existing match file.
        if output_path.exists():
            downloaded_count += 1

    return downloaded_count


# Identify requested match IDs that have not yet been stored locally.
def get_missing_match_ids(match_ids: list[str]):
    output_dir = Path("data/raw")
    missing_match_ids = []

    # Compare each requested match ID against the local file system.
    for match_id in match_ids:
        output_path = output_dir / f"{match_id}.json"

        # Add the match ID to the list if its JSON file is missing.
        if not output_path.exists():
            missing_match_ids.append(match_id)

    return missing_match_ids