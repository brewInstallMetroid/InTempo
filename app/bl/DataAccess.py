'''
Purpose: this class should be used to pass data to business logic
Created: cthompson, 11/9/2026
'''
from app.models import Challenge, DailyChallenge, inTempo_User

class DataAccess:

    def __init__(self, date):
        self.date = date

    # NON STATIC METHODS:

    def getChallengeForDate(self):
        challenges = self.getChallengesList()
        if not challenges:
            return None
        return challenges[self.date.toordinal() % len(challenges)]

    # PLAYER METHODS
    @staticmethod
    def getOrBuildPlayer(player_id):
        player = None
        if player_id:
            player = inTempo_User.objects.filter(uuid=player_id).first()
        return player or inTempo_User()  # unsaved until first guess

    @staticmethod
    def savePlayer(player):
        player.save()

    #STATIC METHODS:

    # CHALLENGE INFO
    @staticmethod
    def getChallengeBySong(song):
        return Challenge.objects.filter(
                song__iexact=song.strip()
            ).first()


    @staticmethod
    def getChallengeByID(challenge_id):
        try:
            return Challenge.objects.get(id=challenge_id)
        except Challenge.DoesNotExist:
            return None

    @staticmethod
    def getRandomChallenge():
        return Challenge.objects.order_by("?").first()

    # SONG INFO
    @staticmethod
    def getSongByChallenge(challenge):
        if challenge is None:
            return None
        return challenge.song

    @staticmethod
    def getClipsByChallenge(challenge):
        if challenge is None:
            return None
        return [
            challenge.clip_1,
            challenge.clip_2,
            challenge.clip_3
        ]
    
    # CHALLENGE LISTING METHODS
    @staticmethod
    def getChallengesNonList():
        return Challenge.objects.all()
    
    @staticmethod
    def getChallengesList():
        return list(Challenge.objects.order_by("id"))

    # DAILY CHALLENGE METHODS

    def getOrCreateDailyChallenge(self):
        existing = DailyChallenge.objects.filter(
            date = self.date
        ).select_related("challenge").first()

        if existing:
            return existing.challenge

        # we should prefer songs not used before
        unused = Challenge.objects.exclude(daily_entries__isnull=False)
        pick_pool   = unused
        if not pick_pool.exists():
            # in this case, everything has been used.  We need to start a fresh cycle
            # we do still need to skip the most recent song, though
            last = (DailyChallenge.objects
                    .filter(date__lt=self.date)
                    .select_related("challenge")
                    .first())
            pick_pool = (Challenge.objects.exclude(pk=last.challenge.pk)
                         if last else Challenge.objects.all())
            if not pick_pool.exists():
                pick_pool = Challenge.objects.all()

        pick = pick_pool.order_by("?").first()
        if pick is None:
            return None # no songs rip

        entry, _ = DailyChallenge.objects.get_or_create(
            date=self.date, 
            defaults={"challenge": pick}
        )
        return entry.challenge
