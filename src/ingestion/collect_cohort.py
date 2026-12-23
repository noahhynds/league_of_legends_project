
# Automate match collection across the entire player cohort by
# repeatedly processing batches until collection is complete.

# Imports
from datetime import datetime, timezone
from src.ingestion.expand_matches import expand_matches


# Coordinate repeated collection batches for the selected player cohort.
def collect_cohort():

    # Define the collection window using UTC Unix timestamps in seconds.
    start_time = int(datetime(2026, 9, 1, tzinfo=timezone.utc).timestamp())
    end_time = int(datetime(2026, 11, 25, tzinfo=timezone.utc).timestamp())

    # Initialize the batch counter for monitoring collection progress.
    batch_number = 1

    # Allow the collection process to be stopped manually.
    try:

        # Continue processing batches until the entire cohort is complete.
        while True:
            print(f"Batch {batch_number}")

            # Process up to three remaining players and download
            # up to 50 missing matches within the collection window.
            is_complete = expand_matches(player_count=3, match_count=50, start_time=start_time, end_time=end_time)

            # Exit the loop when no remaining players require collection.
            if is_complete:
                break

            # Increment the batch counter before the next iteration.
            batch_number += 1

    # Handle manual interruption (Ctrl+C) without displaying a traceback.
    except KeyboardInterrupt:
        print("Collection Interrupted")


# Start automated cohort collection only when this script is run directly.
if __name__ == "__main__":
    collect_cohort()
