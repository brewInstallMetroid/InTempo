"""
GameManager, exactly what it sounds like.
Represents one player's game for one day including streak rules.
"""
from datetime import timedelta, date

from .DataAccess import DataAccess as DA
from .GuessChecker import GuessChecker as GC


class GameManager:
    MAX_GUESSES = 3 # const so we can change this if we ever want to
    LAUNCH_DATE = date(2026, 12, 7) # hard coded for now, can change later if wanted

    def __init__(self, player_id, date):
        self.date = date
        self.challenge = DA(date).getOrCreateDailyChallenge()
        self.player = DA.getOrBuildPlayer(player_id)
        self._startDay()

    def _startDay(self):
        if self.player.game_date != self.date:
            self.player.game_date = self.date
            self.player.guesses_used = 0
            self.player.solved = False

    @property
    def challengeNumber(self): #primarily used for CHALLENGE #<<< display
        return (self.date - self.LAUNCH_DATE).days + 1

    @property
    def isOver(self):
        return self.player.solved or self.player.guesses_used >= self.MAX_GUESSES

    @property
    def currentStreak(self):
        last = self.player.last_day_played
        if last and (self.date - last).days <= 1:
            return self.player.streak_length
        return 0

    def submitGuess(self, guess):
        """Returns True if the guess was counted."""
        if self.isOver or self.challenge is None or not guess.strip():
            return False
        self.player.guesses_used += 1
        self.player.solved = GC.checkGuess(guess, self.challenge)
        if self.isOver:
            self._finishGame()
        DA.savePlayer(self.player)
        return True

    def _finishGame(self):
        if not self.player.solved:
            self.player.streak_length = 0
        elif self.player.last_day_played == self.date - timedelta(days=1):
            self.player.streak_length += 1
        else:
            self.player.streak_length = 1
        self.player.last_day_played = self.date

    def getContext(self):
        used = self.player.guesses_used
        return {
            "challenge": self.challenge,
            "round_num": used if self.isOver else used + 1,
            "guesses_used": used,
            "challenge_number": self.challengeNumber,
            "solved": self.player.solved,
            "game_over": self.isOver,
            "streak": self.currentStreak,
        }
