"""analyzer.py - data loading, cleaning and analysis for the IPL Match Analyzer.

Contains:
    * TeamNotFoundError / VenueNotFoundError  - custom exceptions
    * IPLAnalyzer                              - the main analysis class
"""

import csv
import os

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------
# Lookup dictionaries used while cleaning the data
# --------------------------------------------------------------------------
TEAM_ALIASES = {
    "delhi daredevils": "Delhi Capitals",
    "delhi capitals": "Delhi Capitals",
    "kings xi punjab": "Punjab Kings",
    "punjab kings": "Punjab Kings",
    "rising pune supergiants": "Rising Pune Supergiant",
    "rising pune supergiant": "Rising Pune Supergiant",
    "royal challengers bengaluru": "Royal Challengers Bangalore",
    "royal challengers bangalore": "Royal Challengers Bangalore",
    "pune warriors": "Pune Warriors India",
    "pune warriors india": "Pune Warriors India",
}

# Short names the user may type for head-to-head
TEAM_ABBREVIATIONS = {
    "csk": "Chennai Super Kings",
    "mi": "Mumbai Indians",
    "rcb": "Royal Challengers Bangalore",
    "kkr": "Kolkata Knight Riders",
    "dc": "Delhi Capitals",
    "srh": "Sunrisers Hyderabad",
    "rr": "Rajasthan Royals",
    "pbks": "Punjab Kings",
    "kxip": "Punjab Kings",
    "gt": "Gujarat Titans",
    "lsg": "Lucknow Super Giants",
}

VENUE_ALIASES = {
    "feroz shah kotla": "Arun Jaitley Stadium",
    "arun jaitley stadium": "Arun Jaitley Stadium",
    "punjab cricket association is bindra stadium": "Punjab Cricket Association Stadium",
    "punjab cricket association stadium": "Punjab Cricket Association Stadium",
    "ma chidambaram stadium": "MA Chidambaram Stadium",
    "m. a. chidambaram stadium": "MA Chidambaram Stadium",
    "m chinnaswamy stadium": "M Chinnaswamy Stadium",
    "m.chinnaswamy stadium": "M Chinnaswamy Stadium",
    "rajiv gandhi international stadium": "Rajiv Gandhi International Stadium",
    "rajiv gandhi intl cricket stadium": "Rajiv Gandhi International Stadium",
    "sardar patel stadium": "Narendra Modi Stadium",
    "subrata roy sahara stadium": "Maharashtra Cricket Association Stadium",
    "maharashtra cricket association stadium": "Maharashtra Cricket Association Stadium",
    "dr. y.s. rajasekhara reddy aca-vdca cricket stadium": "Dr YS Rajasekhara Reddy ACA-VDCA Cricket Stadium",
    "dr y.s. rajasekhara reddy aca-vdca cricket stadium": "Dr YS Rajasekhara Reddy ACA-VDCA Cricket Stadium",
    "zayed cricket stadium": "Sheikh Zayed Stadium",
    "sheikh zayed stadium": "Sheikh Zayed Stadium",
}

# The Kaggle file labels some seasons as "2007/08", "2009/10", "2020/21".
# Map them to the year the tournament was actually played.
SEASON_FIXES = {
    "2007/08": 2008,
    "2009/10": 2010,
    "2020/21": 2020,
}


class TeamNotFoundError(Exception):
    """Raised when a team name typed by the user is not in the data."""


class VenueNotFoundError(Exception):
    """Raised when a venue name typed by the user is not in the data."""


class IPLAnalyzer:
    """Loads matches.csv, cleans it and answers all the analysis questions."""

    # Tuple of columns the program cannot work without
    REQUIRED_COLUMNS = (
        "season",
        "team1",
        "team2",
        "toss_winner",
        "toss_decision",
        "winner",
        "venue",
        "player_of_match",
    )

    def __init__(self, filepath="matches.csv"):
        self.filepath = filepath
        self.raw = None   # data exactly as loaded
        self.df = None    # cleaned data
        self.load()

    # ------------------------------------------------------------------
    # Loading and cleaning
    # ------------------------------------------------------------------
    def load(self):
        """Read the CSV file. Raises FileNotFoundError if it is missing."""
        if not os.path.exists(self.filepath):
            raise FileNotFoundError(self.filepath)
        data = pd.read_csv(self.filepath)
        if data.empty:
            raise ValueError("The CSV file contains no rows.")
        self.raw = data
        self.clean()

    @staticmethod
    def normalise_team(name):
        """Return a consistent team name (fixes renamed franchises)."""
        if pd.isna(name):
            return np.nan
        text = " ".join(str(name).split())
        return TEAM_ALIASES.get(text.lower(), text)

    @staticmethod
    def normalise_venue(name):
        """Return a consistent venue name (drops city suffix, fixes aliases)."""
        if pd.isna(name):
            return "Unknown"
        text = " ".join(str(name).split())
        if text.lower() in VENUE_ALIASES:
            return VENUE_ALIASES[text.lower()]
        base = text.split(",")[0].strip()
        return VENUE_ALIASES.get(base.lower(), base)

    @staticmethod
    def clean_season(value):
        """Turn values like '2007/08' or 2016 into a single integer year."""
        text = str(value).strip()
        if text in SEASON_FIXES:
            return SEASON_FIXES[text]
        try:
            return int(text[:4])
        except ValueError:
            return np.nan

    def clean(self):
        """Handle missing values and make names / seasons consistent."""
        df = self.raw.copy()
        df.columns = [c.strip().lower() for c in df.columns]

        missing = [c for c in self.REQUIRED_COLUMNS if c not in df.columns]
        if missing:
            raise ValueError(
                "matches.csv is missing required column(s): " + ", ".join(missing)
            )

        # Remove duplicate matches
        if "id" in df.columns:
            df = df.drop_duplicates(subset="id")
        else:
            df = df.drop_duplicates()

        # Consistent team names
        for col in ("team1", "team2", "toss_winner", "winner"):
            df[col] = df[col].apply(self.normalise_team)

        # Matches with no result have no winner
        if "result" in df.columns:
            no_result = df["result"].astype(str).str.strip().str.lower() == "no result"
            df.loc[no_result, "winner"] = np.nan

        # Rows without teams / toss info cannot be analysed
        df = df.dropna(subset=["team1", "team2", "toss_winner", "toss_decision"])

        # Consistent seasons
        df["season"] = df["season"].apply(self.clean_season)
        df = df.dropna(subset=["season"])
        df["season"] = df["season"].astype(int)

        # Consistent venues
        df["venue"] = df["venue"].apply(self.normalise_venue)

        # Fill remaining missing values
        df["player_of_match"] = df["player_of_match"].fillna("Not Awarded")
        if "city" in df.columns:
            df["city"] = df["city"].fillna("Unknown")
        df["toss_decision"] = df["toss_decision"].astype(str).str.strip().str.lower()

        # Winner column: flag first, then fill
        df["has_winner"] = df["winner"].notna()
        df["winner"] = df["winner"].fillna("No Result")

        # Who batted first / fielded first?
        other_team = np.where(df["toss_winner"] == df["team1"], df["team2"], df["team1"])
        df["bat_first_team"] = np.where(df["toss_decision"] == "bat", df["toss_winner"], other_team)
        df["field_first_team"] = np.where(df["toss_decision"] == "bat", other_team, df["toss_winner"])

        self.df = df.reset_index(drop=True)

    # ------------------------------------------------------------------
    # Helpers to find teams / venues from user input
    # ------------------------------------------------------------------
    def team_names(self):
        """Sorted list of all teams in the cleaned data."""
        return sorted(set(self.df["team1"]) | set(self.df["team2"]))

    def find_team(self, name):
        """Match user input to a team name (case-insensitive, aliases, abbreviations)."""
        key = " ".join(str(name).split()).lower()
        if key in TEAM_ABBREVIATIONS:
            key = TEAM_ABBREVIATIONS[key].lower()
        key = TEAM_ALIASES.get(key, key).lower()
        for team in self.team_names():
            if team.lower() == key:
                return team
        raise TeamNotFoundError(name)

    def venue_names(self):
        """Sorted list of all venues in the cleaned data."""
        return sorted(self.df["venue"].unique())

    def find_venue(self, name):
        """Match user input to a venue. Accepts partial names."""
        key = " ".join(str(name).split()).lower()
        if not key:
            raise VenueNotFoundError([])
        venues = self.venue_names()
        for venue in venues:
            if venue.lower() == key:
                return venue
        matches = [v for v in venues if key in v.lower()]
        if len(matches) == 1:
            return matches[0]
        raise VenueNotFoundError(matches)

    # ------------------------------------------------------------------
    # 1. Dataset overview
    # ------------------------------------------------------------------
    def dataset_overview(self):
        """Return a dictionary describing the raw and cleaned data."""
        seasons = sorted(self.df["season"].unique())
        return {
            "rows": int(self.raw.shape[0]),
            "columns": list(self.raw.columns),
            "dtypes": self.raw.dtypes,
            "missing_raw": self.raw.isnull().sum(),
            "missing_clean": self.df.drop(columns=["has_winner"]).isnull().sum(),
            "clean_rows": int(self.df.shape[0]),
            "seasons": seasons,
            "season_range": (seasons[0], seasons[-1]),
        }

    # ------------------------------------------------------------------
    # 2. Team performance
    # ------------------------------------------------------------------
    def team_performance(self):
        """DataFrame with Team, Played, Won, Win % (no-result matches excluded)."""
        decided = self.df[self.df["has_winner"]]
        rows = []
        for team in self.team_names():
            played = int(((decided["team1"] == team) | (decided["team2"] == team)).sum())
            if played == 0:
                continue
            won = int((decided["winner"] == team).sum())
            rows.append({
                "Team": team,
                "Played": played,
                "Won": won,
                "Win %": round(won / played * 100, 2),
            })
        table = pd.DataFrame(rows)
        return table.sort_values("Win %", ascending=False).reset_index(drop=True)

    def wins_by_team(self):
        """Series: team -> number of wins (highest first)."""
        decided = self.df[self.df["has_winner"]]
        return decided["winner"].value_counts()

    # ------------------------------------------------------------------
    # 3. Toss analysis
    # ------------------------------------------------------------------
    def toss_analysis(self):
        """Dictionary describing how often the toss winner won the match."""
        decided = self.df[self.df["has_winner"]]
        total = len(decided)
        won = int((decided["toss_winner"] == decided["winner"]).sum())
        lost = total - won
        pct = round(won / total * 100, 2) if total else 0.0

        # Extra: does choosing to bat or field matter?
        by_decision = {}
        for decision in ("bat", "field"):
            subset = decided[decided["toss_decision"] == decision]
            n = len(subset)
            w = int((subset["toss_winner"] == subset["winner"]).sum())
            by_decision[decision] = (n, w, round(w / n * 100, 2) if n else 0.0)

        return {"total": total, "won": won, "lost": lost, "pct": pct, "by_decision": by_decision}

    def toss_result_counts(self):
        """Tuple (toss winner won, toss winner lost) for the pie chart."""
        t = self.toss_analysis()
        return (t["won"], t["lost"])

    # ------------------------------------------------------------------
    # 4. Venue analysis
    # ------------------------------------------------------------------
    def venue_analysis(self, venue):
        """Batting first vs fielding first results at one venue."""
        decided = self.df[(self.df["venue"] == venue) & (self.df["has_winner"])]
        total = len(decided)
        bat_wins = int((decided["winner"] == decided["bat_first_team"]).sum())
        field_wins = int((decided["winner"] == decided["field_first_team"]).sum())
        return {
            "venue": venue,
            "total": total,
            "bat_wins": bat_wins,
            "bat_pct": round(bat_wins / total * 100, 2) if total else 0.0,
            "field_wins": field_wins,
            "field_pct": round(field_wins / total * 100, 2) if total else 0.0,
        }

    def all_venues_summary(self):
        """DataFrame with one row per venue (used in the saved report)."""
        rows = []
        for venue in self.venue_names():
            v = self.venue_analysis(venue)
            if v["total"] == 0:
                continue
            rows.append({
                "Venue": venue,
                "Matches": v["total"],
                "Won batting first": v["bat_wins"],
                "Won fielding first": v["field_wins"],
            })
        table = pd.DataFrame(rows)
        return table.sort_values("Matches", ascending=False).reset_index(drop=True)

    # ------------------------------------------------------------------
    # 5. Player of the Match
    # ------------------------------------------------------------------
    def top_players(self, n=10):
        """List of (player, awards) tuples."""
        awards = self.df[self.df["player_of_match"] != "Not Awarded"]["player_of_match"]
        return list(awards.value_counts().head(n).items())

    # ------------------------------------------------------------------
    # 6. Head-to-head
    # ------------------------------------------------------------------
    def head_to_head(self, team_a, team_b):
        """Head-to-head record between two (already validated) teams."""
        if team_a == team_b:
            raise ValueError("Please choose two different teams.")
        df = self.df
        mask = ((df["team1"] == team_a) & (df["team2"] == team_b)) | \
               ((df["team1"] == team_b) & (df["team2"] == team_a))
        games = df[mask]
        played = len(games)
        a_won = int((games["winner"] == team_a).sum())
        b_won = int((games["winner"] == team_b).sum())
        return {
            "team_a": team_a,
            "team_b": team_b,
            "played": played,
            "a_won": a_won,
            "b_won": b_won,
            "no_result": played - a_won - b_won,
        }

    # ------------------------------------------------------------------
    # Data for the line chart
    # ------------------------------------------------------------------
    def matches_per_season(self):
        """Series: season -> matches played."""
        return self.df.groupby("season").size().sort_index()

    # ------------------------------------------------------------------
    # 8. Report
    # ------------------------------------------------------------------
    def build_report(self):
        """Return the whole summary as one text string."""
        info = self.dataset_overview()
        toss = self.toss_analysis()
        lines = []
        add = lines.append

        add("=" * 60)
        add("IPL MATCH ANALYZER - SUMMARY REPORT")
        add("=" * 60)
        add("")
        add("DATASET")
        add(f"  Matches (rows)  : {info['rows']}")
        add(f"  Columns         : {len(info['columns'])}")
        add(f"  Seasons covered : {info['season_range'][0]} - {info['season_range'][1]}")
        add("")

        add("TEAM PERFORMANCE (no-result matches excluded)")
        add(self.team_performance().to_string(index=False))
        add("")

        add("TOSS ANALYSIS")
        add(f"  Matches with a winner       : {toss['total']}")
        add(f"  Toss winner won the match   : {toss['won']}")
        add(f"  Toss winner lost the match  : {toss['lost']}")
        add(f"  Toss winner win percentage  : {toss['pct']:.2f}%")
        for decision, (n, w, p) in toss["by_decision"].items():
            add(f"  Chose to {decision:<5}: {n} matches, toss winner won {w} ({p:.2f}%)")
        add("")

        add("VENUE ANALYSIS")
        add(self.all_venues_summary().to_string(index=False))
        add("")

        add("TOP 10 PLAYER OF THE MATCH WINNERS")
        for rank, (player, count) in enumerate(self.top_players(10), start=1):
            add(f"  {rank:>2}. {player:<25} {count}")
        add("")

        if toss["pct"] > 55:
            verdict = "Winning the toss appears to give a noticeable advantage."
        elif toss["pct"] < 50:
            verdict = "Toss winners actually won slightly less than half of their matches."
        else:
            verdict = "Winning the toss gives only a marginal advantage (close to a coin flip)."
        add("CONCLUSION")
        add("  " + verdict)
        return "\n".join(lines)

    def save_report(self, filename):
        """Save the summary. .csv -> CSV file, anything else -> text file."""
        if not os.path.splitext(filename)[1]:
            filename += ".txt"

        if filename.lower().endswith(".csv"):
            toss = self.toss_analysis()
            with open(filename, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["TOSS ANALYSIS"])
                writer.writerow(["Matches with a winner", toss["total"]])
                writer.writerow(["Toss winner won", toss["won"]])
                writer.writerow(["Toss winner lost", toss["lost"]])
                writer.writerow(["Toss winner win %", toss["pct"]])
                writer.writerow([])
                writer.writerow(["TEAM PERFORMANCE"])
                table = self.team_performance()
                writer.writerow(list(table.columns))
                writer.writerows(table.values.tolist())
                writer.writerow([])
                writer.writerow(["TOP 10 PLAYER OF THE MATCH"])
                writer.writerow(["Player", "Awards"])
                writer.writerows(self.top_players(10))
        else:
            with open(filename, "w", encoding="utf-8") as f:
                f.write(self.build_report())
        return filename
