
# Collect an initial set of matches from a seed player to begin data ingestion.

# Imports
from src.ingestion.riot_client import (
    get_puuid,
    get_match_ids,
)
from src.ingestion.match_storage import download_missing_matches


# Retrieve and download a specified number of matches from a seed player.
def collect_seed_matches(game_name: str, tag_line: str, count: int = 5):

    # Resolve the player's Riot ID into their unique PUUID.
    puuid = get_puuid(game_name, tag_line)

    # Retrieve the first page of the player's match history.
    match_ids = get_match_ids(puuid)

    # Exit early if the player has no available matches.
    if len(match_ids) == 0:
        print("No matches yet")
        return

    # Select the requested number of match IDs and download missing files.
    download_missing_matches(match_ids[:count])


# Execute seed collection only when this script is run directly.
if __name__ == "__main__":

    # Use the selected seed player to collect five initial matches.
    collect_seed_matches("GuppyWoo", "NA1", count=5)
