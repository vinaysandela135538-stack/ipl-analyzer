"""main.py - menu-driven front end for the IPL Match Analyzer.

Run with:  python main.py
"""

import os

import pandas as pd

from analyzer import IPLAnalyzer, TeamNotFoundError, VenueNotFoundError
import charts

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_FILE = os.path.join(BASE_DIR, "matches.csv")

MENU = (
    "1. Dataset overview",
    "2. Team performance",
    "3. Toss analysis",
    "4. Venue analysis",
    "5. Top Player of the Match winners",
    "6. Head-to-head record",
    "7. Show charts",
    "8. Save report",
    "0. Exit",
)


# --------------------------------------------------------------------------
# Loading
# --------------------------------------------------------------------------
def load_analyzer():
    """Load the dataset, asking for another path if the file is missing."""
    path = DEFAULT_FILE
    while True:
        try:
            return IPLAnalyzer(path)
        except FileNotFoundError:
            print(f"Error: file not found -> {path}")
        except (ValueError, pd.errors.ParserError, pd.errors.EmptyDataError) as err:
            print(f"Error: could not read the dataset ({err}).")
        path = input("Enter the path to matches.csv (or 0 to exit): ").strip().strip('"')
        if path == "0":
            return None


# --------------------------------------------------------------------------
# Menu actions
# --------------------------------------------------------------------------
def show_overview(analyzer):
    info = analyzer.dataset_overview()
    print("\nOption 1: Dataset overview")
    print(f"Rows    : {info['rows']}  (after cleaning: {info['clean_rows']})")
    print(f"Columns : {len(info['columns'])}")
    print(f"Seasons : {info['season_range'][0]} - {info['season_range'][1]} "
          f"({len(info['seasons'])} seasons)")

    print("\nColumn names and data types:")
    for col, dtype in info["dtypes"].items():
        print(f"  {col:<20}{dtype}")

    print("\nMissing values (before cleaning):")
    missing = info["missing_raw"]
    missing = missing[missing > 0]
    if missing.empty:
        print("  None")
    for col, count in missing.items():
        print(f"  {col:<20}{count}")

    print("\nMissing values (after cleaning):")
    missing = info["missing_clean"]
    missing = missing[missing > 0]
    if missing.empty:
        print("  None")
    for col, count in missing.items():
        print(f"  {col:<20}{count}")


def show_team_performance(analyzer):
    table = analyzer.team_performance()
    print("\nOption 2: Team performance")
    print(f"{'Team':<30}{'Played':>8}{'Won':>6}{'Win %':>9}")
    for _, row in table.iterrows():
        print(f"{row['Team']:<30}{row['Played']:>8}{row['Won']:>6}{row['Win %']:>9.2f}")


def show_toss_analysis(analyzer):
    t = analyzer.toss_analysis()
    print("\nOption 3: Toss analysis")
    print(f"Matches with a winner       : {t['total']}")
    print(f"Toss winner won the match   : {t['won']}")
    print(f"Toss winner lost the match  : {t['lost']}")
    print(f"Toss winner win percentage  : {t['pct']:.2f}%")
    print("\nBy toss decision:")
    for decision, (n, w, p) in t["by_decision"].items():
        print(f"  Chose to {decision:<5}: {n} matches, toss winner won {w} ({p:.2f}%)")


def show_venue_analysis(analyzer):
    print("\nOption 4: Venue analysis")
    while True:
        name = input("Enter venue name (or press Enter to go back, ? to list venues): ").strip()
        if not name:
            return
        if name == "?":
            for venue in analyzer.venue_names():
                print("  -", venue)
            continue
        try:
            venue = analyzer.find_venue(name)
        except VenueNotFoundError as err:
            suggestions = err.args[0]
            if suggestions:
                print("Several venues match. Be more specific:")
                for s in suggestions:
                    print("  -", s)
            else:
                print("Venue not found. Please try again.")
            continue
        v = analyzer.venue_analysis(venue)
        print(f"\n{venue}")
        print(f"Matches with a winner : {v['total']}")
        print(f"Won batting first     : {v['bat_wins']} ({v['bat_pct']:.2f}%)")
        print(f"Won fielding first    : {v['field_wins']} ({v['field_pct']:.2f}%)")
        return


def show_top_players(analyzer):
    print("\nOption 5: Top 10 Player of the Match winners")
    print(f"{'Rank':<6}{'Player':<28}{'Awards':>6}")
    for rank, (player, count) in enumerate(analyzer.top_players(10), start=1):
        print(f"{rank:<6}{player:<28}{count:>6}")


def ask_team(analyzer, prompt):
    """Keep asking until a valid team is entered. Returns None if user presses Enter."""
    while True:
        name = input(prompt + " (or press Enter to go back)\n").strip()
        if not name:
            return None
        try:
            return analyzer.find_team(name)
        except TeamNotFoundError:
            print("Team not found. Please try again.")


def show_head_to_head(analyzer):
    print("\nOption 6: Head-to-head record")
    print("Teams: " + ", ".join(analyzer.team_names()))
    team_a = ask_team(analyzer, "Enter first team:")
    if team_a is None:
        return
    team_b = ask_team(analyzer, "Enter second team:")
    if team_b is None:
        return
    try:
        h = analyzer.head_to_head(team_a, team_b)
    except ValueError as err:
        print(err)
        return
    print(f"\nMatches played : {h['played']}")
    print(f"{h['team_a']} won : {h['a_won']}")
    print(f"{h['team_b']} won : {h['b_won']}")
    print(f"No result : {h['no_result']}")


def show_charts(analyzer):
    print("\nOption 7: Show charts (close each chart window to see the next one)")
    try:
        paths = charts.show_all_charts(analyzer, show=True)
    except Exception as err:  # e.g. no display available
        print(f"Could not display charts: {err}")
        paths = charts.show_all_charts(analyzer, show=False)
    print("Charts saved to:")
    for p in paths:
        print("  -", p)


def save_report(analyzer):
    print("\nOption 8: Save report")
    name = input("Enter file name (e.g. summary.txt or summary.csv):\n").strip()
    if not name:
        print("File name cannot be empty.")
        return
    target = os.path.join(BASE_DIR, name)  # absolute paths are kept as they are
    try:
        saved = analyzer.save_report(target)
        print(f"Report saved to {os.path.basename(saved)}")
    except OSError as err:
        print(f"Could not save the report: {err}")


# --------------------------------------------------------------------------
# Menu loop
# --------------------------------------------------------------------------
def get_choice():
    """Return a valid menu number, or None if the input is invalid."""
    raw = input("Enter your choice:\n").strip()
    try:
        choice = int(raw)
    except ValueError:
        print("Invalid input. Please enter a number from 0 to 8.")
        return None
    if choice < 0 or choice > 8:
        print("Invalid input. Please enter a number from 0 to 8.")
        return None
    return choice


def main():
    analyzer = load_analyzer()
    if analyzer is None:
        print("Thank you for using IPL Match Analyzer.")
        return

    # Dictionary mapping menu numbers to functions
    actions = {
        1: show_overview,
        2: show_team_performance,
        3: show_toss_analysis,
        4: show_venue_analysis,
        5: show_top_players,
        6: show_head_to_head,
        7: show_charts,
        8: save_report,
    }

    while True:
        print("\n===== IPL MATCH ANALYZER =====")
        for item in MENU:
            print(item)
        choice = get_choice()
        if choice is None:
            continue
        if choice == 0:
            print("Thank you for using IPL Match Analyzer.")
            break
        actions[choice](analyzer)


if __name__ == "__main__":
    main()
