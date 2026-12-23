
# Create a reproducible cohort of players active during the initial observation period.

# Imports
import pandas as pd
from pathlib import Path


# Randomly select a fixed cohort of eligible players for data collection.
def create_player_cohort(player_count: int = 100):
    output_path = Path("data/processed/player_cohort.csv")

    # Preserve the existing cohort to ensure consistency across collection runs.
    if output_path.exists():
        print("Player cohort already exists. Skipping creation.")
        return

    # Define the source file containing processed participant records.
    file_path = Path("data/processed/player_matches.csv")

    # Load match records and parse game dates as datetime values.
    df = pd.read_csv(file_path, parse_dates=["game_date"])

    # Define the eligibility window using UTC timestamps.
    start_date = pd.Timestamp("2026-09-01", tz="UTC")
    end_date = pd.Timestamp("2026-09-15", tz="UTC")

    # Retain matches within the eligibility window, excluding the end date.
    df_filtered = df[(df["game_date"] >= start_date) & (df["game_date"] < end_date)].copy()

    # Extract unique player identifiers so each eligible player has
    # an equal chance of being selected, regardless of match frequency.
    puuid = df_filtered["puuid"].drop_duplicates()
    n_unique = len(puuid)
    print(f"Eligible players: {n_unique}")

    # Randomly sample players without exceeding the available population.
    # Use a fixed random seed to ensure reproducible sampling.
    sample = puuid.sample(n=min(n_unique, player_count), random_state=42)
    print(f"Selected players: {len(sample)}")

    # Save the selected player identifiers without the pandas index.
    sample.to_csv(output_path, index=False)
    print(f"Successfully saved: {output_path}")


# Execute cohort creation only when this script is run directly.
if __name__ == "__main__":
    create_player_cohort(player_count=100)
