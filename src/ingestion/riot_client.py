
# Handle authentication, API requests, and data retrieval from Riot Games.

# Imports
import os
import time
import requests
from dotenv import load_dotenv

# Load environment variables, overriding previously loaded values.
load_dotenv(override=True)

# Retrieve the API key without hardcoding credentials.
API_KEY = os.getenv("RIOT_API_KEY")


# Send an authenticated API request with rate-limit retry handling.
def riot_request(url: str, params=None):

    # Allow a maximum of five request attempts.
    for i in range(5):

        # Space requests to reduce the risk of exceeding API rate limits.
        time.sleep(1.3)

        # Send an authenticated GET request with optional query parameters.
        response = requests.get(
            url,
            headers={"X-Riot-Token": API_KEY},
            params=params,
            timeout=15)

        # HTTP 429 indicates that the API rate limit has been exceeded.
        if response.status_code == 429:

            # Raise an HTTP error if the final attempt is rate-limited.
            if i == 4:
                response.raise_for_status()

            # Use Riot's requested waiting period, defaulting to 120 seconds.
            retry_after = int(response.headers.get("Retry-After", 120))

            print(f"Attempt {i + 1}. Rate limit reached. Waiting {retry_after} seconds.")
            time.sleep(retry_after)

        else:
            # Return non-rate-limited responses to the calling function.
            return response


# Retrieve an account response using a player's Riot ID.
def get_account(game_name: str, tag_line: str):

    # Construct the account endpoint using the game name and tag line.
    url = (
        "https://americas.api.riotgames.com"
        f"/riot/account/v1/accounts/by-riot-id/{game_name}/{tag_line}"
    )

    response = riot_request(url)

    return response


# Retrieve a player's unique PUUID from their Riot account.
def get_puuid(game_name: str, tag_line: str):
    response = get_account(game_name, tag_line)

    # Raise an exception if the API returns an HTTP error.
    response.raise_for_status()

    # Convert the JSON response into a Python dictionary.
    account_data = response.json()

    # Extract the persistent player identifier.
    puuid = account_data.get("puuid")

    return puuid


# Retrieve a page of match IDs within an optional time window.
def get_match_ids(
        puuid: str,
        start: int = 0,
        count: int = 100,
        start_time: int | None = None,
        end_time: int | None = None):

    # Construct the match history endpoint for the specified player.
    url = (
        "https://americas.api.riotgames.com"
        f"/lol/match/v5/matches/by-puuid/{puuid}/ids"
    )

    # Define pagination and optional Unix timestamp filters in seconds.
    params = {"start": start, "count": count, "startTime": start_time, "endTime": end_time}

    response = riot_request(url, params=params)
    response.raise_for_status()

    # Convert the JSON response into a list of match identifiers.
    match_ids = response.json()

    return match_ids


# Retrieve all available match IDs through paginated API requests.
def get_all_match_ids(puuid: str, start_time: int | None = None, end_time: int | None = None):

    # Initialize the match collection and pagination parameters.
    all_match_ids = []
    start = 0
    count = 100

    # Continue retrieving pages until the available matches are exhausted.
    while True:
        match_ids = get_match_ids(puuid, start=start, count=count, start_time=start_time, end_time=end_time)

        print(f"Start: {start}, Matches retrieved: {len(match_ids)}")

        # Append individual match IDs to the accumulated list.
        all_match_ids.extend(match_ids)

        # A partial or empty page indicates the end of the match history.
        if len(match_ids) < count:
            break

        # Advance the pagination offset to the next page.
        start += count

    return all_match_ids


# Retrieve detailed match and participant data for a match ID.
def get_match_details(match_id: str):

    # Construct the endpoint for an individual match.
    url = (
        "https://americas.api.riotgames.com"
        f"/lol/match/v5/matches/{match_id}"
    )

    response = riot_request(url)
    response.raise_for_status()

    # Convert the nested JSON response into a Python dictionary.
    match_data = response.json()

    return match_data