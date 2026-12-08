from django.db import models
from uuid import uuid4
from datetime import timedelta

class Challenge(models.Model):
    """Table of challeges"""
    song = models.CharField(max_length=255)
    artist = models.CharField(max_length=255)
    youtube_link = models.URLField(max_length=500)

    clip_1 = models.FileField(upload_to="clips/")
    clip_2 = models.FileField(upload_to="clips/")
    clip_3 = models.FileField(upload_to="clips/")

    def __str__(self):
        return f"{self.song} - {self.artist}"

    class Meta:
        ordering = ["song"]

class DailyChallenge(models.Model):
    """Relates a challenge to a given day."""
    date = models.DateField(unique=True)
    challenge = models.ForeignKey(
        Challenge, on_delete=models.PROTECT, related_name="daily_entries"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-date"]

    def __str__(self):
        return f"{self.date}: {self.challenge.song}"

class inTempo_User(models.Model):
    """Anonymous player, identified by a cookie."""
    MAX_GUESSES = 3

    uuid = models.UUIDField(primary_key=True, default=uuid4, editable=False)
    last_day_played = models.DateField(null=True, blank=True)  # last finished game
    streak_length = models.PositiveIntegerField(default=0)

    # progress on the current day's game
    game_date = models.DateField(null=True, blank=True)
    guesses_used = models.PositiveSmallIntegerField(default=0)
    solved = models.BooleanField(default=False)

    @property
    def game_over(self):
        return self.solved or self.guesses_used >= self.MAX_GUESSES

    def start_day(self, today):
        if self.game_date != today:
            self.game_date = today
            self.guesses_used = 0
            self.solved = False

    def record_guess(self, correct, today):
        self.start_day(today)
        if self.game_over:
            return
        self.guesses_used += 1
        self.solved = correct
        if self.game_over:
            if not correct:
                self.streak_length = 0
            elif self.last_day_played == today - timedelta(days=1):
                self.streak_length += 1
            else:
                self.streak_length = 1
            self.last_day_played = today
        self.save()

    def current_streak(self, today):
        if self.last_day_played and (today - self.last_day_played).days <= 1:
            return self.streak_length
        return 0

    def __str__(self):
        return f"{self.uuid} {self.last_day_played} {self.streak_length}"
