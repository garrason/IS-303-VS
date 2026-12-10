from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

from team_season import TeamSeason


URL = "https://www.scrapethissite.com/pages/forms/"


def download_page(url):
    # Request the HTML and stop if the website returns an HTTP error.
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    # Parse the HTML so we can search for elements like table rows and links.
    return BeautifulSoup(response.text, "html.parser")


def read_team_seasons(page):
    seasons = []
    # Find team rows inside the table. The header has no team class.
    rows = page.select("table tr.team")
    if not rows:
        raise ValueError("No team-season rows were found on the page.")

    for row in rows:
        # Read the text from each cell in the current row.
        cells = [cell.get_text(strip=True) for cell in row.select("td")]
        name, year, wins, losses, ot_losses, win_pct, goals_for, goals_against = cells[:8]
        # Convert numeric text to numbers and keep blank overtime losses as None.
        season = TeamSeason(
            name, int(year), int(wins), int(losses),
            int(ot_losses) if ot_losses else None,
            float(win_pct), int(goals_for), int(goals_against),
        )
        seasons.append(season)

    return seasons


def collect_team_seasons():
    # Collect page 1 first because it also contains the numbered page links.
    first_page = download_page(URL)
    seasons = read_team_seasons(first_page)

    for link in first_page.select("ul.pagination a[href]"):
        label = link.get_text(strip=True)
        # Follow numbered links after page 1. This skips the arrow links.
        if label.isdigit() and int(label) > 1:
            # Turn the link into a full URL and add that page’s records to the list.
            page_url = urljoin(URL, link["href"])
            seasons.extend(read_team_seasons(download_page(page_url)))

    return seasons


def print_summary(seasons):
    # Each True result adds one to the count.
    winning_count = sum(season.has_winning_record() for season in seasons)
    # The key tells max() which statistic to compare across team-seasons.
    most_wins = max(seasons, key=lambda season: season.wins)
    highest_win_pct = max(seasons, key=lambda season: season.win_percentage)
    best_differential = max(seasons, key=TeamSeason.goal_differential)

    print(f"Records collected: {len(seasons)}")
    print(f"Winning team-seasons: {winning_count}")
    print(f"Most wins: {most_wins.team_name} ({most_wins.year}), {most_wins.wins} wins")
    print(
        f"Highest win percentage: {highest_win_pct.team_name} "
        f"({highest_win_pct.year}), {highest_win_pct.win_percentage:.1%}"
    )
    print(
        f"Greatest goal differential: {best_differential.team_name} "
        f"({best_differential.year}), {best_differential.goal_differential():+d}"
    )


def main():
    seasons = collect_team_seasons()
    # Convert each object to a dictionary. Pandas makes one row per dictionary.
    report = pd.DataFrame([season.to_dict() for season in seasons])
    # Keep overtime losses as whole numbers while allowing blank cells.
    report["Overtime Losses"] = report["Overtime Losses"].astype("Int64")
    # Save the CSV next to this script and leave out the DataFrame row numbers.
    csv_path = Path(__file__).with_name("hockey_team_statistics.csv")
    report.to_csv(csv_path, index=False)
    print_summary(seasons)
    print(f"Saved {csv_path.name}")


# Run main() when this file is executed directly.
if __name__ == "__main__":
    main()
