
# Maintain a persistent collection manifest to track player-level
# download progress and support resumable data ingestion.

# Imports
import pandas as pd
from pathlib import Path


# Update and save collection progress for each player and collection window.
def save_collection_manifest(collection_records: list[dict]):

    # Define the final manifest path and temporary file path.
    output_path = Path("data/processed/player_collection_status.csv")
    temp_path = output_path.with_suffix(".tmp")

    # Convert the latest collection records into a DataFrame.
    collection_df = pd.DataFrame(collection_records)

    # Load previously recorded collection progress if a manifest exists.
    if output_path.exists():
        existing_df = pd.read_csv(output_path)

        # Combine existing and new records while resetting the row index.
        collection_df = pd.concat(
            [existing_df, collection_df],
            ignore_index=True
        )

    # Retain only the most recent collection record for each player
    # and collection window, preserving records for other time windows.
    collection_df = collection_df.drop_duplicates(
        subset=["puuid", "start_time", "end_time"],
        keep="last"
    )

    # Ensure the destination directory exists before saving.
    output_dir = output_path.parent
    output_dir.mkdir(parents=True, exist_ok=True)

    # Write to a temporary CSV file to protect the existing manifest
    # from incomplete writes if collection is interrupted.
    collection_df.to_csv(temp_path, index=False)

    # Atomically replace the existing manifest after writing is complete.
    temp_path.replace(output_path)

    # Display the updated collection status and confirm successful storage.
    print(collection_df.to_string(index=False))
    print(f"Successfully saved: {output_path}")