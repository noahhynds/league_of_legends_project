# Transform raw nested JSON match data into a structured tabular dataset
# containing one record per match participant for downstream analysis.

# Imports
import json
from pathlib import Path
import pandas as pd


# Load and deserialize an individual JSON match file.
def load_match(file_path: Path) -> dict:

    # Open the JSON file and deserialize its contents into a Python dictionary.
    with open(file_path, "r") as file:
        match_data = json.load(file)

    return match_data


# Extract match-level attributes from a loaded match dictionary.
def extract_match_metadata(match_data: dict) -> dict:

    # Extract match-level information shared by all participants.
    match_id = match_data["metadata"]["matchId"]
    game_creation = match_data["info"]["gameCreation"]
    game_start = match_data["info"]["gameStartTimestamp"]
    game_end = match_data["info"]["gameEndTimestamp"]
    game_duration = match_data["info"]["gameDuration"]

    # Convert Unix timestamps from milliseconds to UTC datetime objects.
    # Retain the creation, start and end timestamps to distinguish between
    # match initialization, actual gameplay and match completion.
    game_date = pd.to_datetime(game_creation, unit="ms", utc=True)
    game_start_date = pd.to_datetime(game_start, unit="ms", utc=True)
    game_end_date = pd.to_datetime(game_end, unit="ms", utc=True)

    # Extract additional match-level attributes describing the game mode,
    # software version and matchmaking queue.
    game_mode = match_data["info"]["gameMode"]
    game_version = match_data["info"]["gameVersion"]
    queue_id = match_data["info"]["queueId"]

    # Return structured match-level information that can be reused
    # across all participants within the current match.
    return {
        "match_id": match_id,
        "game_date": game_date,
        "game_start_date": game_start_date,
        "game_end_date": game_end_date,
        "game_duration": game_duration,
        "game_mode": game_mode,
        "game_version": game_version,
        "queue_id": queue_id
    }


# Construct participant-level records for an individual match.
def extract_participant_records(match_data: dict, match_metadata: dict) -> list[dict]:

    # Initialize a list to accumulate records for the current match.
    participant_records = []

    # Retrieve the list of participant dictionaries from the raw match data.
    participants = match_data["info"]["participants"]

    # Iterate through each participant within the current match.
    for participant in participants:

        # Extract participant identifiers, gameplay statistics,
        # performance metrics and surrender information.
        puuid = participant["puuid"]
        kills = participant["kills"]
        win = participant["win"]
        champion_name = participant["championName"]
        time_played = participant["timePlayed"]
        deaths = participant["deaths"]
        assists = participant["assists"]
        champ_level = participant["champLevel"]
        team_position = participant["teamPosition"]
        game_ended_early_surrender = participant["gameEndedInEarlySurrender"]
        game_ended_surrender = participant["gameEndedInSurrender"]
        summoner_level = participant["summonerLevel"]
        team_early_surrender = participant["teamEarlySurrendered"]

        # Flatten match-level and participant-level attributes into
        # a single dictionary representing one participant in one match.
        #
        # Dictionary unpacking (**) inserts the existing match metadata
        # into the new dictionary without modifying the original dictionary
        # or manually repeating the shared match-level attributes.
        participant_record = {
            **match_metadata,

            # Player identity and in-game characteristics.
            "puuid": puuid,
            "summoner_level": summoner_level,
            "champion_name": champion_name,
            "champ_level": champ_level,
            "team_position": team_position,

            # Participant performance and time played.
            "win": win,
            "kills": kills,
            "deaths": deaths,
            "assists": assists,
            "time_played": time_played,

            # Match and team surrender indicators.
            "game_ended_early_surrender": game_ended_early_surrender,
            "game_ended_surrender": game_ended_surrender,
            "team_early_surrender": team_early_surrender
        }

        # Append the individual participant dictionary as a single record.
        participant_records.append(participant_record)

    # Return all participant records after processing the entire match.
    return participant_records


# Process raw match files into a participant-level DataFrame.
def process_matches(raw_dir: Path) -> pd.DataFrame:

    # Initialize a list to accumulate participant records across all matches.
    match_records = []

    # Retrieve all matching JSON file paths.
    # Convert the iterator into a list so the total number of files
    # can be calculated before processing begins.
    match_files = list(raw_dir.glob("*.json"))
    total_matches = len(match_files)

    print(f"Processing {total_matches:,} match files...")

    # Iterate through all raw JSON match files.
    # enumerate() provides both the file path and the current iteration
    # number, starting at 1, for progress reporting.
    for i, file_path in enumerate(match_files, start=1):

        # Load and deserialize the raw JSON match file.
        match_data = load_match(file_path)

        # Extract match-level attributes once per match so they can
        # be reused across all participants.
        match_metadata = extract_match_metadata(match_data)

        # Construct a list of flattened participant-level dictionaries
        # by combining match metadata with individual participant attributes.
        participant_records = extract_participant_records(
            match_data,
            match_metadata
        )

        # Extend the accumulated dataset with individual participant records.
        # extend() adds each dictionary separately, rather than inserting
        # the entire participant list as a nested list.
        match_records.extend(participant_records)

        # Report progress every 1,000 matches and upon completion.
        # The modulo operator identifies multiples of 1,000, while the
        # second condition ensures the final match count is always reported.
        if i % 1000 == 0 or i == total_matches:
            percentage = (i / total_matches) * 100

            print(
                f"Processed {i:,}/{total_matches:,} matches "
                f"({percentage:.1f}%)"
            )

    # Convert the accumulated list of dictionaries into a pandas DataFrame.
    # Each dictionary becomes a row, and its keys become column names.
    return pd.DataFrame(match_records)


# Save the processed participant-level DataFrame to a CSV file.
def save_processed_matches(df: pd.DataFrame, output_path: Path) -> None:

    # Create the parent directory of the destination file if necessary.
    # parents=True creates any missing ancestor directories.
    # exist_ok=True prevents an error if the directory already exists.
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # Export the DataFrame to CSV without including the pandas row index.
    df.to_csv(output_path, index=False)

    # Confirm that the processed dataset has been successfully saved.
    print(f"Successfully saved: {output_path}")


# Execute the processing pipeline only when this script is run directly.
# The main guard prevents automatic processing when these functions
# are imported into another script, notebook or testing module.
if __name__ == "__main__":

    # Define the source directory containing downloaded raw JSON files.
    raw_dir = Path("data/raw")

    # Define the destination path for the processed participant dataset.
    output_path = Path("data/processed/player_matches.csv")

    # Execute the transformation pipeline and retrieve the resulting DataFrame.
    matches = process_matches(raw_dir)

    # Save the processed DataFrame to the specified CSV file.
    save_processed_matches(matches, output_path)