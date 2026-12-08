"""charts.py - Matplotlib charts for the IPL Match Analyzer.

Every chart is saved as a PNG inside the charts/ folder (handy for the README)
and, optionally, shown in a window.
"""

import os

import matplotlib.pyplot as plt

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CHART_DIR = os.path.join(BASE_DIR, "charts")


def _finish(fig, filename, show):
    """Save the figure, optionally show it, then close it."""
    os.makedirs(CHART_DIR, exist_ok=True)
    path = os.path.join(CHART_DIR, filename)
    fig.savefig(path, dpi=150, bbox_inches="tight")
    if show:
        plt.show()
    plt.close(fig)
    return path


def wins_by_team_chart(wins, show=True):
    """Bar chart: wins by each team. `wins` is a pandas Series."""
    fig, ax = plt.subplots(figsize=(11, 6))
    bars = ax.bar(wins.index, wins.values, color="#1f77b4")
    ax.bar_label(bars, padding=2)
    ax.set_title("Wins by Each IPL Team")
    ax.set_xlabel("Team")
    ax.set_ylabel("Number of Wins")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()
    return _finish(fig, "wins_by_team.png", show)


def toss_pie_chart(won, lost, show=True):
    """Pie chart: did the toss winner win or lose the match?"""
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie(
        [won, lost],
        labels=["Toss winner won", "Toss winner lost"],
        autopct="%1.1f%%",
        startangle=90,
        colors=["#2ca02c", "#d62728"],
    )
    ax.set_title("Did the Toss Winner Win the Match?")
    return _finish(fig, "toss_pie.png", show)


def matches_per_season_chart(per_season, show=True):
    """Line chart: matches played in each season. `per_season` is a Series."""
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(per_season.index, per_season.values, marker="o", color="#ff7f0e")
    ax.set_title("Matches Played in Each IPL Season")
    ax.set_xlabel("Season")
    ax.set_ylabel("Matches Played")
    ax.set_xticks(list(per_season.index))
    plt.setp(ax.get_xticklabels(), rotation=45)
    ax.grid(True, linestyle="--", alpha=0.5)
    fig.tight_layout()
    return _finish(fig, "matches_per_season.png", show)


def show_all_charts(analyzer, show=True):
    """Create all three required charts. Returns the list of saved file paths."""
    won, lost = analyzer.toss_result_counts()
    return [
        wins_by_team_chart(analyzer.wins_by_team(), show),
        toss_pie_chart(won, lost, show),
        matches_per_season_chart(analyzer.matches_per_season(), show),
    ]
