
# Transform raw nested JSON match data into a structured tabular dataset
# containing one record per match participant for downstream analysis.

# Imports
import json
from pathlib import Path
import pandas as pd


# Define the directory containing downloaded raw JSON match files.
raw_dir = Path("data/raw")

# Initialize a list to accumulate participant-level match records.
match_records = []

# Iterate through all JSON match files in the raw data directory.
for file_path in raw_dir.glob("*.json"):

    # Deserialize the JSON file into a Python dictionary.
    with open(file_path, "r") as file:
        match_data = json.load(file)

    # Extract match-level information shared by all participants.
    match_id = match_data["metadata"]["matchId"]
    game_creation = match_data["info"]["gameCreation"]
    game_duration = match_data["info"]["gameDuration"]

    # Convert the Unix creation timestamp from milliseconds to UTC datetime.
    game_date = pd.to_datetime(game_creation, unit="ms", utc=True)

    # Retrieve the list of participant dictionaries for the current match.
    participants = match_data["info"]["participants"]

    # Extract additional match-level attributes.
    game_mode = match_data["info"]["gameMode"]
    game_version = match_data["info"]["gameVersion"]
    queue_id = match_data["info"]["queueId"]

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
        match_record = {

            # Match information shared across participants.
            "match_id": match_id,
            "game_date": game_date,
            "game_duration": game_duration,
            "game_mode": game_mode,
            "game_version": game_version,
            "queue_id": queue_id,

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

        # Append the flattened participant record to the accumulated dataset.
        match_records.append(match_record)


# Convert the list of participant dictionaries into a pandas DataFrame.
# Each dictionary becomes a row, and its keys become column names.
df = pd.DataFrame(match_records)


# Initial data inspection and validation.

# Display the resulting DataFrame.
print(df)

# Display the number of rows and columns.
print(df.shape)

# Inspect the inferred data type of each column.
print(df.dtypes)

# Count missing values in each column.
print(df.isna().sum())

# Count repeated match-participant combinations using a composite key.
print(df.duplicated(subset=["match_id", "puuid"]).sum())


# Dataset summary.

# Count distinct matches and participant identifiers.
print("Unique matches:", df["match_id"].nunique())
print("Unique players:", df["puuid"].nunique())

# Identify the earliest and latest match creation timestamps.
print("Earliest match:", df["game_date"].min())
print("Latest match:", df["game_date"].max())


# Export processed data.

# Define and create the processed data directory if necessary.
output_dir = Path("data/processed")
output_dir.mkdir(parents=True, exist_ok=True)

# Define the destination path for the processed participant dataset.
output_path = output_dir / "player_matches.csv"

# Export the DataFrame to CSV without including the pandas row index.
df.to_csv(output_path, index=False)

# Confirm that the processed dataset has been successfully saved.
print(f"Successfully saved: {output_path}")