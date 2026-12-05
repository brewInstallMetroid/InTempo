# InTempo: Stabilization Plan and Completion Todo List

**NOTE TO GROUP** - if any of this sounds amiss, edit it and let me know!!!
**ANOTHER NOTE TO GROUP** - this todo list was made by generative ai to speed this along... so some of this will likely be incorrect.  If you find something that needs changing change it and commit to ***main***.  Don't make a pull request for something like that, we need to get going.

**Goal:** a web app that plays a new song every day for people to guess.
**Core loop:** one song per day → up to 3 clips/guesses → win or lose → see results.

---

## [[DONE]] Part 1: Post-Merge Regression Triage

#### I (Chris) will handle post-merge regression.  Should be quick.

---

## Part 2: Todo List to Finish the App

### Phase 0: Stabilize

- [x] Complete Part 1 and get CI green **(CHRIS)**

### Phase 1: Data and content

- [x] `Challenge` model: title, artist, 3 audio clips, accepted titles (alternate spellings)
- [ ] `DailyChallenge` model: unique `date` → `Challenge`
- [x] Seed **at least 30–60 songs** with three clips each (content is the real bottleneck; start early and split across the team)
- [x] Audio storage and serving: configure `MEDIA_ROOT`/`MEDIA_URL`; keep large audio out of git **done already, shared and distributed via Discord, will all be added to deployment on Monday**

### Phase 2: Daily challenge selection

- [ ] Select-today's-song logic that avoids repeats until the pool is exhausted
- [ ] **Lazy generation:** on the first request of the day, `get_or_create` today's `DailyChallenge` (simpler and more robust than a scheduler)
- [ ] Optional backup: management command `generate_daily` triggered by cron
- [ ] Handle the empty-pool case without crashing
- [ ] Handle the race where two simultaneous first requests create duplicates (unique date constraint plus catching `IntegrityError`)

### Phase 3: Game logic

- [ ] Player identity: anonymous cookie holding a UUID, mapped to a `PlayerSession`
- [ ] `PlayerDailyGame` (one per player per day): guess count, revealed clips, status
- [ ] `Guess` records: submitted text, normalized text, correct or not, attempt number
- [ ] Guess validation: normalize (case, punctuation, whitespace, "the", accents) and compare against accepted titles; exact-after-normalization is fine for v1
- [ ] State machine: wrong guess with attempts left reveals the next clip; correct or third wrong ends the game
- [ ] **Server-side enforcement:** reject guesses after the game is over; never allow a fourth guess
- [ ] **Don't leak answers:** the API must not send the title or URLs of unrevealed clips to the browser
- [ ] Streak and stats updates on game completion (current streak, longest streak, played, wins, losses); define behavior when a player misses a day

### Phase 4: API endpoints

- [ ] Get today's game state (resumes a game in progress after refresh)
- [ ] Submit guess
- [ ] Get results for the completed game
- [ ] Consistent JSON error handling and CSRF handling for the JS client

### Phase 5: Front end

- [ ] Main game page: audio player, guess input, attempt indicators (3 boxes), play-clip controls
- [ ] Reveal the next clip after a wrong guess
- [ ] Win/lose screen showing song title, artist, and a link (e.g. the YouTube link from the model)
- [ ] Restore state on reload; show a "come back tomorrow" state after finishing
- [ ] Countdown to the next song
- [ ] Mobile-friendly layout (most players will be on phones)
- [ ] Error and loading states (audio fails to load, network errors)
- [ ] Basic accessibility: keyboard use, labels, don't rely on color alone for right/wrong

### Phase 6: Admin tooling

- [ ] Use Django's built-in admin for adding, editing, and deleting songs and uploading clips (covers "Manage Song Database" without a custom UI)
- [ ] Admin validation: all three clips present, at least one accepted title
- [ ] Ability to override or schedule a specific day's song

### Phase 7: Quality and launch

- [ ] Unit tests: normalization, guess state machine, streak logic (especially day-boundary edge cases), daily selection
- [ ] A few integration tests through the HTTP endpoints
- [ ] Production settings: `DEBUG=False`, secret key from env, `ALLOWED_HOSTS`, HTTPS
- [ ] Serve static and media properly (nginx or whitenoise) and run under gunicorn
- [ ] Back up the SQLite database; make sure deploys never overwrite it
- [ ] README: setup, deploy, and how to add songs
- [ ] Play-test with real people before launch

---

## OPTIONAL (not core functionality)

- [ ] Statistics page (win rate, guess distribution, streak display). The core loop only needs the streak updated, not a polished stats screen.
- [ ] Share-results button (emoji grid, Wordle-style)
- [ ] Fuzzy/typo-tolerant matching and autocomplete over the song list
- [ ] Custom admin UI beyond Django's built-in admin
- [ ] Separate `GuessChecker` / `GuessValidator` / manager class layers from the class diagram (the diagram has overlapping classes; a couple of service modules is plenty at this size)
- [ ] A scheduler/task runner for daily generation (lazy generation makes it unnecessary)
- [ ] Archive mode (play past days' songs)
- [ ] User accounts and cross-device streak syncing
- [ ] Dark mode, animations, sound effects
- [ ] Hard mode, genre or decade themes, per-song difficulty ratings
- [ ] Analytics, rate limiting, abuse protection
- [ ] Postgres migration
