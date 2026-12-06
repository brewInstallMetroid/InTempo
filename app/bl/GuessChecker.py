from .DataAccess import DataAccess as DA
import re
import unicodedata

'''
Purpose: This class should handle verification of guesses
Created: 11/9 cthompson
'''
class GuessChecker:

    def __init__(self, date):
        self.date = date

    # NON STATIC METHODS


    # STATIC METHODS
    @staticmethod
    def normalize(text):
        # strip accents, lowercase, drop punctuation, collapse whitespace
        text = unicodedata.normalize("NFKD", text)
        text = "".join(c for c in text if not unicodedata.combining(c))
        text = re.sub(r"[^\w\s]", "", text.lower())
        return " ".join(text.split())

    @staticmethod
    def checkGuess(guess, challenge):
        if not guess or not guess.strip() or challenge is None:
            return False

        return (GuessChecker.normalize(guess) == GuessChecker.normalize(challenge.song))




