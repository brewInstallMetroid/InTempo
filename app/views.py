from django.shortcuts import render
from django.http import HttpResponse
from django.template import loader
from django.utils import timezone

# we probably shouldn't include models here so that our data access can be separate from the front end.
from .bl.GuessChecker import GuessChecker as GC
from .bl.DataAccess import DataAccess as DA

oDataAccess   = DA(timezone.localdate())
# uncomment GC obj init if you need to use or create a method that needs a stored date.
# oGuessChecker = GC(timezone.localdate())

# Create your views here.
def index(request):

    is_correct = None
    challenge = oDataAccess.getOrCreateDailyChallenge()

    if request.method == "POST":
        guess = request.POST.get("guess", "")
        is_correct = GC.checkGuess(guess, challenge)

    context = {
        "challenge": challenge,
        "is_correct": is_correct
    }

    return render(request, "index.html", context)

# db logic moved to DataAccess
def challenge_list(request):
    all_challenges = DA.getChallengesNonList()
    context = {
        "challenges": all_challenges
    }
    return render(request, "index.html", context)
