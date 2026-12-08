# IPL Match Analyzer

A menu-driven Python program that analyses past IPL match data to answer one question:
**does winning the toss help a team win the match?** It also reports team, venue and
player performance and supports the findings with charts.

Built with **Pandas, NumPy and Matplotlib**.

## Dataset

- Source: *IPL Complete Dataset* on Kaggle (`matches.csv`)
- Seasons covered: **FILL IN (e.g. 2008 - 2024)**
- Rows: **FILL IN**
- Columns: **FILL IN - copy from menu option 1** (e.g. `id, season, city, date, match_type, player_of_match, venue, team1, team2, toss_winner, toss_decision, winner, result, result_margin, target_runs, target_overs, super_over, method, umpire1, umpire2`)

### Data cleaning
- Column names are lower-cased and checked for required columns.
- Duplicate matches are removed.
- Renamed teams are merged (Delhi Daredevils -> Delhi Capitals, Kings XI Punjab -> Punjab Kings, etc.).
- Venue names are standardised (city suffix removed, renamed stadiums merged).
- Seasons such as `2007/08` are converted to a single year (`2008`).
- Missing `player_of_match` -> "Not Awarded", missing `city` -> "Unknown".
- Matches with no result are kept in the data but **excluded from win percentages**.

## Project structure

```
ipl-match-analyzer/
├── main.py            # menu loop (run this)
├── analyzer.py        # IPLAnalyzer class, cleaning and analysis
├── charts.py          # Matplotlib charts
├── matches.csv        # dataset (download from Kaggle)
├── charts/            # saved chart images
├── requirements.txt
└── README.md
```

## How to run

1. Download `matches.csv` from Kaggle and place it in this folder.
2. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
3. Run:
   ```
   python main.py
   ```

## Menu

```
1. Dataset overview
2. Team performance
3. Toss analysis
4. Venue analysis
5. Top Player of the Match winners
6. Head-to-head record
7. Show charts
8. Save report
0. Exit
```

Invalid input, unknown team/venue names and a missing `matches.csv` are all handled
without crashing.

## Charts

Run option **7** to generate these. Images are saved in the `charts/` folder.

### 1. Bar chart - Wins by each team
![Wins by team](charts/wins_by_team.png)

**Explanation:** FILL IN after running. Example: "Mumbai Indians have the most wins,
followed by Chennai Super Kings. Teams that played for fewer seasons (e.g. Deccan Chargers,
Gujarat Lions) have fewer wins simply because they played fewer matches, so total wins should
be read together with the win % in option 2."

### 2. Pie chart - Did the toss winner win the match?
![Toss pie chart](charts/toss_pie.png)

**Explanation:** FILL IN after running. Example: "The toss winner won about XX% of matches
and lost YY%. A value close to 50% means the toss gives little or no real advantage."

### 3. Line chart - Matches played in each season
![Matches per season](charts/matches_per_season.png)

**Explanation:** FILL IN after running. Example: "The number of matches rises as teams were
added (e.g. 2011 with 10 teams, 2022 onwards with 10 teams again) and dips in seasons with
fewer teams or disruptions."

## Conclusion

FILL IN with your finding, e.g. "Toss winners won XX% of decided matches, so winning the toss
gives only a small advantage. Chasing/fielding first is slightly more successful at most venues."

## Concepts used

- **Class:** `IPLAnalyzer`, custom exceptions `TeamNotFoundError`, `VenueNotFoundError`
- **User-defined modules:** `analyzer.py`, `charts.py`
- **Data structures:** lists (team/venue names), tuples (menu, required columns, results), dictionaries (aliases, menu actions, results)
- **Exception handling:** missing file, invalid menu input, unknown team/venue, file-save errors
- **File handling:** report saved as `.txt` or `.csv`
