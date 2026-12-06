from django.db import models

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
	"""User information"""
	uuid = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
	last_day_played = models.DateField()
	streak_length = models.IntegerField()
	
	def __str__(self):
		return f"{self.uuid} {self.last_day_played} {self.streak_length}"
