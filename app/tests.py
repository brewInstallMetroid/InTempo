from django.test import TestCase
from datetime import date, timedelta

from django.contrib.staticfiles.testing import StaticLiveServerTestCase
from django.test import TestCase, override_settings
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from .bl.GameManager import GameManager
from .bl.GuessChecker import GuessChecker
from .models import Challenge, inTempo_User

DAY = date(2026, 1, 10)

# HELPER
def make_challenge():
    return Challenge.objects.create(
        song="Test Song", artist="Test Artist",
        youtube_link="https://youtube.com/watch?v=test",
        clip_1="clips/1.mp3", clip_2="clips/2.mp3", clip_3="clips/3.mp3")


# NO BROWSER
class GameLogicTests(TestCase):
    def setUp(self):
        make_challenge()

    def win(self, player_id, day):
        game = GameManager(player_id, day)
        game.submitGuess("Test Song")
        return game

    def test_guess_ignores_case_and_punctuation(self):
        challenge = Challenge.objects.get()
        self.assertTrue(GuessChecker.checkGuess("  test, SONG! ", challenge))

    def test_blank_guess_is_not_counted(self):
        game = GameManager(None, DAY)
        self.assertFalse(game.submitGuess("   "))
        self.assertEqual(inTempo_User.objects.count(), 0)

    def test_consecutive_wins_increase_streak(self):
        first = self.win(None, DAY)
        second = self.win(first.player.uuid, DAY + timedelta(days=1))
        self.assertEqual(second.currentStreak, 2)


    def test_missed_day_restarts_streak(self):
        first = self.win(None, DAY)
        later = DAY + timedelta(days=3)
        self.assertEqual(GameManager(first.player.uuid, later).currentStreak, 0)
        self.assertEqual(self.win(first.player.uuid, later).currentStreak, 1)

    def test_no_guesses_after_win(self):
        game = self.win(None, DAY)
        self.assertFalse(game.submitGuess("Test Song"))
        self.assertEqual(game.currentStreak, 1)




# BROWSER
@override_settings(FAKE_DATE=DAY)
class BrowserTests(StaticLiveServerTestCase):
    def setUp(self):
        make_challenge()
        options = webdriver.ChromeOptions()
        options.add_argument("--headless=new")
        self.browser = webdriver.Chrome(options=options)  # fresh cookies per test
        self.addCleanup(self.browser.quit)
        self.browser.get(self.live_server_url)

    def guess(self, text):
        old_page = self.browser.find_element(By.TAG_NAME, "html")
        self.browser.find_element(By.ID, "guess").send_keys(text)
        self.browser.find_element(By.CLASS_NAME, "submit-btn").click()
        wait = WebDriverWait(self.browser, 5)
        wait.until(EC.staleness_of(old_page))
        wait.until(EC.presence_of_element_located((By.CLASS_NAME, "footer")))

    def text(self):
        return self.browser.find_element(By.TAG_NAME, "body").text

    def clip_count(self):
        return len(self.browser.find_elements(By.TAG_NAME, "audio"))

    def test_first_visit(self):
        self.assertEqual(self.clip_count(), 1)
        self.assertIn("Current streak: 0", self.text())

    def test_wrong_guess_reveals_next_clip(self):
        self.guess("wrong")
        self.assertEqual(self.clip_count(), 2)
        self.assertIn("Incorrect! Try again.", self.text())

    def test_correct_guess_wins(self):
        self.guess("Test Song")
        self.assertIn("The song was Test Song by Test Artist.", self.text())
        self.assertIn("Current streak: 1", self.text())

    def test_three_wrong_guesses_end_game(self):
        for _ in range(3):
            self.guess("wrong")
        self.assertIn("Game over.", self.text())
        self.assertEqual(self.browser.find_elements(By.ID, "guess"), [])

    def test_result_survives_refresh(self):
        self.guess("Test Song")
        self.browser.refresh()
        self.assertIn("Current streak: 1", self.text())
        self.assertEqual(self.browser.find_elements(By.ID, "guess"), [])
