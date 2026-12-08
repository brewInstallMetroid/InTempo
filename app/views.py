from django.shortcuts import render, redirect
from django.http import HttpResponse
from django.template import loader
from django.utils import timezone
from django.conf import settings

# we probably shouldn't include models here so that our data access can be separate from the front end.
# from .bl.GuessChecker import GuessChecker as GC
from .bl.DataAccess import DataAccess as DA
from .bl.GameManager import GameManager as GM #manages player session, see code for more info

COOKIE = "intempo_player"
oDataAccess   = DA(timezone.localdate())
# uncomment GC obj init if you need to use or create a method that needs a stored date.
# oGuessChecker = GC(timezone.localdate())

# Create your views here.
def index(request):
    player_id = request.get_signed_cookie(COOKIE, default=None)
    # this is mostly for testing.  At start time if you use the following:
    #   ~> FAKE_DATE=2026-12-10 python manage.py runserver
    # you can test the application with dates other than the current date.
    today = settings.FAKE_DATE or timezone.localdate()
    game = GM(player_id, today)

    if request.method == "POST":
        response = redirect("index")
        if game.submitGuess(request.POST.get("guess", "")):
            response.set_signed_cookie(
                COOKIE, str(game.player.uuid), max_age=60*60*24*365,
                httponly=True, samesite="Lax")
        return response

    return render(request, "index.html", game.getContext())# db logic moved to DataAccess

def challenge_list(request):
    all_challenges = DA.getChallengesNonList()
    context = {
        "challenges": all_challenges
    }
    return render(request, "index.html", context)
