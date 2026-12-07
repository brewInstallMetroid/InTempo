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
	round_num = request.session.get("visit_count", 0)
	
	print(f"After: {round_num}")
	if request.method == "POST":
		guess = request.POST.get("guess", "")
		is_correct = GC.checkGuess(guess, challenge)
		
		if is_correct == False:
			round_num += 1

	request.session["visit_count"] = round_num
	
	context = {
		"challenge": challenge,
		"is_correct": is_correct,
		"round_num": round_num
	}

	return render(request, "index.html", context)

# db logic moved to DataAccess
def challenge_list(request):
    all_challenges = DA.getChallengesNonList()
    context = {
        "challenges": all_challenges
    }
    return render(request, "index.html", context)
