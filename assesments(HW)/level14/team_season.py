class TeamSeason:
    # Each TeamSeason object represents one team in one season.

    def __init__(self, team_name, year, wins, losses, overtime_losses,
                 win_percentage, goals_for, goals_against):
        # Store the values on this object so its methods can use them.
        self.team_name = team_name
        self.year = year
        self.wins = wins
        self.losses = losses
        self.overtime_losses = overtime_losses
        self.win_percentage = win_percentage
        self.goals_for = goals_for
        self.goals_against = goals_against

    def goal_differential(self):
        # Subtract goals allowed from goals scored.
        return self.goals_for - self.goals_against

    def has_winning_record(self):
        # Count overtime losses when available. A blank value adds zero.
        total_losses = self.losses + (self.overtime_losses or 0)
        return self.wins > total_losses

    def to_dict(self):
        # The keys become CSV column names, and the values fill one row.
        return {
            "Team Name": self.team_name,
            "Year": self.year,
            "Wins": self.wins,
            "Losses": self.losses,
            "Overtime Losses": self.overtime_losses,
            "Win Percentage": self.win_percentage,
            "Goals For": self.goals_for,
            "Goals Against": self.goals_against,
            "Goal Differential": self.goal_differential(),
            "Winning Record": self.has_winning_record(),
        }
