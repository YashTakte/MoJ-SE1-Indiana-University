#### ICE 1: MoJ Kickoff - Repo & Round-Trip Sync
* **Date:** 2025-10-20
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Roles:**
  * Repo Admin: `@github-ytakte`
  * Process Lead: `@github-ytakte`
  * Dev Crew: `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Summary of Work:** Created the repo. The Process Lead pushed the test scaffold (Sync 1).
  The Dev Crew locally verified 'pytest' and 'flask run' before pushing app.py.
  Completed a final round-trip sync (Sync 2).
* **Evidence & Reflection:** The Dev Crew manually ran pytest to get local evidence.
  This process relies on trust.

  What is the professional risk of relying on every engineer
  to remember to run tests, and how does this build the case for automation (CI)?
  
  **Answer:** When teams rely on memory/trust, tests can be skipped under time pressure,
  allowing regressions into main. CI runs tests on every push/PR and blocks merges on failures,
  reducing risk and protecting team velocity.

---

#### ICE 2: The CI/CR "Fire Drill"
* **Date:** 2025-10-22
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`

**Roles**
- **Repo Admin (gatekeeper):** `@github-ytakte`
- **Process Lead (Actions/PR/log):** `@github-ytakte`
- **Dev Crew (CI YAML → Green):** `@github-shahshan`
- **Dev Crew (Failing Test + Fix):** `@github-lelluri`
- **Reviewer/Scribe:** `@github-ntuhl`, `@github-perezand`

**In-Class Timeline (what we did)**
1. **Safety Net (Green ✅):** Added `.github/workflows/main.yml` and verified the pipeline ran tests and passed on the self-hosted runners.
2. **Fire Drill (Red ❌):** Added `test_intentional_failure` to intentionally break CI.
3. **Code Review:** Process Lead opened the PR and assigned all members; reviewers left diagnostic comments.
4. **Gatekeeping:** Repo Admin Requested Changes until CI returned to green.
5. **Fix (Green ✅):** Removed the failing test; CI re-ran and passed.
6. **Approval:** Repo Admin Approved the PR.  

**Evidence & Reflection**
- **What this proved:** Our automated checks and review gates catch regressions before merge. The team practiced the full loop: Green -> Red -> Green and Request-Changes -> Approve.
- **Why it de-risks individual work:** Everyone now has a working template (YAML + review process). When doing the solo drill, adding a bad test will reliably turn the PR red, forcing a fix before approval—reducing "it works on my machine" risk and protecting `main`.

**Homework Evidence Links**
- `@github-ytakte`: [Individual demo PR](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/7)
- `@github-shahshan`: [Individual demo PR](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/11)
- `@github-lelluri`: [Individual demo PR](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/10)
- `@github-perezand`: [Individual demo PR](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/9)
- `@github-ntuhl`: [Individual demo PR](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/8)

---

#### ICE 7: The Ministry's Filing Cabinet
* **Date:** 2025-10-27
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`
* **Roles:**
    * Repo Admin: `@github-shahshan`
    * Process Lead: `@github-lelluri`
    * Dev Crew: `@github-ytakte`, `@github-perezand`
    * Scribe/QA: `@github-shahshan`
* **Summary of Work:** Installed SQLAlchemy/Migrate, configured SQLite, defined the User and Joke models, generated the initial migration, and upgraded the DB.
* **Evidence & Reflection:** In `migrations/versions/<hash>_create_user_and_joke_tables.py`, the `upgrade()` function applies schema changes (creates tables/columns/indexes). The `downgrade()` function reverses those changes to return the DB to the prior state.

---
#### ICE 8: Enforcing Quality (The Refactoring Workshop)
* **Date:** 2025-10-29
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`

* **Roles:**
  * Repo Admin (git & env): `@github-shahshan`
  * Dev Crew (code & tests): `@github-ytakte`, `@github-lelluri`
  * Process Lead (CI & config): `@github-perezand`

* **Summary of Work:** We refactored the app from a single `app.py` to a proper `moj/` package (`moj/__init__.py`, `moj/routes.py`, `moj/models.py`), removed `app.py`, moved `models.py` into `moj/`, fixed imports (`from moj import db`), added a “proof-of-life” test at `tests/test_routes.py`, and introduced a parallel **flake8** lint job in `.github/workflows/main.yml` alongside the **pytest** job. We resolved lint errors (E302/E305/E501/E122/W503) by formatting `__init__.py`, `routes.py`, `models.py`, and simplifying `moj/config.py`.

* **Evidence:**
  * **Feature branch/PR:** _ICE 8: Enforcing Quality_ -> `main`
  * **CI runs:** both **Tests** and **Lint** jobs passing (Green ✅)
  * **Changed files:** `moj/` package added, `.flake8` present, `tests/test_routes.py` added, `main.yml` updated with `test` and `lint` jobs

* **Reflection (pytest vs flake8 - immediate value):**
  * **flake8** gave **instant, cheap feedback** during the refactor (spacing/continuation/long-line errors surfaced before runtime), preventing noisy PRs and keeping the codebase consistent across teammates and OSes.  
  * **pytest** validates behavior and catches regressions, but it only helps after the code runs.  
  * **Conclusion:** For *immediate* value during this refactor, **flake8** helped us ship a clean, uniform package quickly; pytest remains essential for correctness as features grow.
 
 ---

 #### HW 3 / A08: The Linter Audit
* **Date:** 2025-10-30
* **Team Members & Files Cleaned:**
  * `moj/__init__.py`: @github-ntuhl
  * `moj/config.py`: @github-lelluri
  * `moj/routes.py`: @github-ytakte
  * `tests/conftest.py`: @github-perezand
  * `tests/test_models.py`: @github-shahshan
* **Reflection Files Submitted:**
  * ✅ reflections/lec4-@github-ntuhl.md
  * ✅ reflections/lec4-@github-lelluri.md
  * ✅ reflections/lec4-@github-ytakte.md
  * ✅ reflections/lec4-@github-perezand.md
  * ✅ reflections/lec4-@github-shahshan.md
* **Summary of Work:** The team audited all Python files with flake8, fixed issues where needed, and documented reflections. We ignore E402 per instructor guidance to support intentional late imports that avoid circular dependencies. CI runs `lint` in parallel with `test`. The PR passed green on its first run.

---

#### A09 - Project Cycle 1: The Foundation
* **Date:** 2025-10-30
* **Summary of Work:** Final quality check before Cycle 2. All tests and linting passed, CI green, ethics.md added.

---

#### ICE 9: The "Front Door" (User Registration & Login)
* **Date:** 2025-11-03
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Roles:**
  * Repo Admin: `@github-ytakte`
  * Process Lead: `@github-shahshan`
  * Dev Crew (Backend): `@github-ntuhl`, `@github-perezand`
  * Dev Crew (Frontend): `@github-lelluri`
* **Summary of Work:** Installed `flask-wtf`, `flask-login`, and `email_validator`; updated `requirements.txt`. Added `LoginForm` and `RegistrationForm` in `moj/forms.py`, implemented `/login` and `/register` POST logic in `moj/routes.py`, created Jinja templates, and protected `/` with `@login_required`. Ran `flask db migrate`/`flask db upgrade`.
* **Evidence & Reflection:**  
  **Q:** What is the purpose of `form.validate_on_submit()` and what two things does it check?  
  **A:** It returns `True` only on an HTTP **POST** when (1) the **CSRF token** is valid and (2) all **field validators** pass (e.g., `DataRequired`, `Email`, `EqualTo`).

---

#### HW 4: Change Password Feature (Team Best) 
* **Date:** 2025-11-04
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Individual PRs:**
  * @github-ytakte: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/21
  * @github-shahshan: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/23
  * @github-lelluri: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/19
  * @github-perezand: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/22
  * @github-ntuhl: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/20
* **"Team Best" Selection:**
  * **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/21
  * **Justification:** Cleanest implementation; passed all unit tests (pytest) and linting (flake8); correct route protection with @login_required; clear flash messages; strong form validation; and extra credit password-        complexity validator (validate_new_password) meeting all rules (length ≥15, digit, uppercase, lowercase, symbol).

 ---

 #### ICE 10: The "Profile Page" (A Filtered Read)
* **Date:** 2025-11-05
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Roles:**
    * Repo Admin: `@github-lelluri`
    * Process Lead: `@github-ntuhl`
    * Dev Crew: `@github-ytakte`, `@github-perezand`, `@github-shahshan`
* **Summary of Work:** Created a dynamic route `/profile/<username>` that loads a specific user and only their jokes; added `profile.html` to render the filtered list; updated `_navigation.html` with My Profile / Staff Lounge Admin links and made author names on `index.html` clickable to their profile pages.
* **Evidence & Reflection:** In the `profile` route we used `User.query.filter_by(username=username).first_or_404()`.
`first_or_404()` returns the first matching record or immediately raises a 404 HTTP error if none exists. This is better than `.first()` because it (1) avoids `None` handling and template crashes, (2) returns the correct RESTful status code for a missing user, and (3) keeps the route logic and tests simpler and safer.

---

#### HW 5: Edit and Delete Jokes (Team Best)
* **Date:** 2025-11-07
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`

* **Individual PRs (Required for individual credit):**
  * @github-ytakte: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/31 
  * @github-shahshan: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/29 
  * @github-lelluri: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/30
  * @github-perezand: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/28 
  * @github-ntuhl: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/27 

* **"Team Best" Selection:**
    * **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/31 
    * **Justification:** Clean AuthZ (`abort(403)` if `joke.author != current_user`), proper GET pre-population, POST-only Delete route, and comprehensive tests (`test_edit_joke`, `test_cannot_edit_others_joke`, `test_delete_joke`, `test_cannot_delete_others_joke`) all passing (11/11). Addressed style issues (PEP 8) and SQLAlchemy 2.0 warnings via `db.session.get(...)`. Extra credit challenge (Delete) fully implemented and tested.

---

#### ICE 11: "Admin Powers & Inheritance"
* **Date:** 2025-11-10
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`
* **Roles:**
    * Repo Admin: `@github-ytakte`
    * Dev Crew (Backend): `@github-shahshan`
    * Process Lead: `@github-lelluri`
    * QA Crew: `@github-lelluri`
* **Summary of Work:** Refactored config to .env (DATABASE_URL fallback). Added flask init-admin <username>. Built admin-only Edit Joke using AdminJokeForm (inherits JokeForm) and a child template extending edit_joke.html. Added RBAC routes and tests.
* **Evidence & Reflection:**
   * Evidence: new moj/commands.py; AdminJokeForm in forms.py; routes admin_panel & admin_edit_joke; admin_edit_joke.html extends edit_joke.html; tests in tests/test_admin.py (admin=200, user=403, edit works).
   * Reflection: Inheritance reduced duplication and kept user/admin flows consistent. Trade-offs: tighter coupling to base form/template (changes ripple), and need to document extension points ({% block admin_content %}, added justification). RBAC enforced server-side (link ≠ auth).
 
---

### Assignment 11 (A11): Admin Modify User
* **Date:** 2025-11-12
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/38
* **Justification:** This PR cleanly followed the ICE-11 pattern, added `AdminUserForm`, `admin_edit_user` route with RBAC, and the `admin_edit_user.html` template. It also pre-populates the role on GET, validates justification on POST, and includes focused unit tests (happy + negative paths) that pass locally and in CI.

* **Individual Contributions:**
  * @github-ytakte: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/38
  * @github-shahshan: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/37
  * @github-lelluri: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/34
  * @github-perezand: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/36
  * @github-ntuhl: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/35

* **Reflection:** Replicating the Joke admin pattern for Users reinforced separation of concerns between forms, routes, and templates. The trickiest bit was getting the `SelectField` to pre-populate on GET and ensuring CSRF/test settings didn’t block the POST flow in unit tests.

---

#### ICE 12: "Joke Ratings" (Many-to-Many)
* **Date:** 2025-11-12
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Roles:**
    * Repo Admin: `@github-lelluri`
    * Process Lead: `@github-shahshan`
    * Dev Crew (Backend): `@github-ytakte`, `@github-perezand`
    * QA Crew: `@github-ntuhl`
* **Summary of Work:** Implemented a full-stack “Joke Rating” feature by adding a `Rating` association model (many-to-many between `User` and `Joke`) with a `score` payload, building `RatingForm`, adding `/rate_joke/<id>` with business rules (no self-rating, no double-rating), updating templates to show average rating and rate links, and writing unit/functional tests.
* **Evidence & Reflection:** This was our first many-to-many with a payload. The same pattern can power favorites/bookmarks, follows, badges/achievements, topic votes, and reactions with extra fields (e.g., weight, visibility, timestamp).

---

### HW 7 (A13): The "@admin_required" Decorator
* **Date:** 2025-11-13
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/45
* **Justification:** Clean, DRY refactor; all admin routes use the decorator; tests pass.

* **Individual Contributions:**
  * @github-ytakte: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/45
  * @github-shahshan: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/43 
  * @github-lelluri: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/44
  * @github-perezand: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/41 
  * @github-ntuhl: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/42 

* **Reflection:** Decorators centralized RBAC logic and removed duplication, making routes easier to read and maintain.

---

#### ICE 13: "The Logging Service"
* **Date:** 2025-11-17
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Roles:**
    * Repo Admin: `@github-ytakte`
    * Dev Crew (Backend): `@github-shahshan`
    * Process Lead: `@github-ntuhl`, `@github-perezand`
    * QA Crew: `@github-lelluri`
* **Summary of Work:** We introduced a unified `UserAction` audit model with class constants and refactored `admin_edit_joke` to persist justification text as a log entry. The admin panel now renders a chronological audit log of privileged actions, and tests were updated to assert log creation and contents.
* **Evidence & Reflection:** The `UserAction` table records who did what, when, and to which target, which improves traceability and accountability. Key questions we discussed: data ownership and retention (how long to keep logs and who can access them), privacy/compliance (PII minimization, honoring deletion requests/right-to-be-forgotten), performance/scale (indexing, archiving, partitioning once logs reach billions of rows), security (protecting log integrity and preventing tampering), and governance (clear policies for when logs are reviewed and by whom).

---

#### HW 9 (A14): The Full-Stack Logger
* **Date:** 2025-11-19
* **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/52
* **Justification:** We chose this PR because it cleanly implemented all required A14 tasks plus both extra credit features, with full test coverage (including new tests for login logging, admin user edits, My Activity, prune history, and CSV export) and no flake8 style issues. It also had the smallest diff needed to complete the assignment and kept the routes, models, forms, and templates consistent with the existing code style.

* **Individual Contributions:**
  * @github-ytakte: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/52 
  * @github-shahshan: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/50 
  * @github-lelluri: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/51
  * @github-perezand: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/49 
  * @github-ntuhl: https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/48 

* **Reflection:** This assignment showed how one flexible model (`UserAction`) can be “hooked” into multiple parts of the app to power both admin tooling and user-facing features like My Activity. The trickiest part was getting the extra-credit prune history behavior and tests right while keeping timestamps, filters, and style (flake8) consistent with the rest of the codebase.

---

#### ICE 14: "Paying Our Debt" (Security Refactor & Testing)
* **Date:** 2025-11-19
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Roles:**
    * Repo Admin: `@github-ytakte`
    * Process Lead: `@github-shahshan`, `@github-lelluri`
    * QA Crew: `@github-perezand`, `@github-ntuhl`
* **Summary of Work:** Refactored the app to securely load the SECRET_KEY from the .env file instead of a hardcoded fallback, paying off our technical debt. Added a new security test (`test_xss_attack_is_escaped`) to prove that jokes containing `<script>` tags are safely escaped and not executed as XSS.
* **Evidence & Reflection:** Jinja2 currently escapes HTML by default, but this test protects us from future changes where someone might accidentally disable escaping (for example, by using the `|safe` filter or rendering raw HTML). If a future refactor reintroduces an XSS vulnerability, this test will fail immediately, giving us an early warning before insecure code is deployed.

---

#### HW 7: Pragmatic Engineering (A 12-Factor App Analysis)
* **Date:** 2025-11-20
* **Team Members Present:** `@github-ytakte`, `@github-shahshan`, `@github-lelluri`, `@github-perezand`, `@github-ntuhl`
* **Link to Final Report:** [REPORT.md](./REPORT.md)

* **Assigned Rules:**
    * `@github-ytakte`: Rule III - Config
    * `@github-shahshan`: Rule IV - Backing Services
    * `@github-lelluri`: Rule V - Build, Release, Run
    * `@github-perezand`: Rule X - Dev/Prod Parity
    * `@github-ntuhl`: Rule XI - Logs

* **Summary of Work:** Each team member analyzed one 12-Factor rule and found a realistic scenario where breaking that rule is actually a reasonable engineering choice. We used AI to help with brainstorming, but we wrote our own explanations of why the violation makes sense and what the trade-offs are.

* **Evidence & Reflection:** Writing this report helped us stop thinking about the 12-Factor App as a strict checklist and start seeing it as a set of strong defaults. We learned that it’s okay to be pragmatic and break a rule when the context is small, offline, or tightly constrained, as long as we stay honest about the risks and keep a forward-thinking path open in case the app needs to scale or move to the cloud later.

---

#### ICE 15: "Shipping Containers"
* **Date:** 2025-12-01
* **Roles:**
    * Repo Admin: `@github-ytakte`
    * Dev Crew (Systems): `@github-shahshan`
    * Process Lead (Ops): `@github-lelluri`
    * QA Crew: `@github-perezand`, `@github-ntuhl`
* **Summary:** Containerized the MoJ app using Docker and Docker Compose. Added PostgreSQL as the backing database, ran Alembic migrations inside the `web` container, and verified that user/joke data persists across `docker-compose down` / `up`.
* **Evidence:**
    * **Screenshot of `docker ps` showing `web` and `db` containers running:**

      ![Screenshot 2025-12-01 165414](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/assets/29249/121060a4-e308-4d82-bf3f-6cfdba90b072)

    * **Screenshot of the app running on `http://localhost:5000` with a logged-in user and a joke visible:**
 
      ![Screenshot 2025-12-01 165340](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/assets/29249/2ea8add8-6b47-4beb-9006-bb9c79da5098)
      
* **Reflection:** We used `--host=0.0.0.0` so Flask listens on all network interfaces inside the container; if we only listened on `127.0.0.1`, Docker wouldn’t be able to expose port 5000 to the host, and the app would not be reachable from our browser. If we change `POSTGRES_PASSWORD` in `docker-compose.yml` but forget to update the matching environment variables (or `.env` values) used by the app, the `web` container will fail to connect to the `db` container with an authentication error. This exercise showed how small config mismatches can break the whole stack, and why centralizing secrets via env vars is so important.

---

#### ICE 16: "The AI Rater"
* **Date:** 2025-12-03
* **Roles:**
    * Repo Admin: `@github-ntuhl`
    * Process Lead (Ops): `@github-ytakte`
    * Dev Crew (Backend): `@github-shahshan`
    * QA Crew: `@github-perezand`, `@github-lelluri`
* **Summary:** Added the `ai-service` container (a mock AI Flask app) to our Docker stack and wired the MoJ `submit_joke` route to call it using an HTTP POST with JSON. When a joke is submitted, the web app now sends the joke text to the AI service and flashes back the AI’s random rating and score.
* **Evidence:**
    * **Screenshot of the AI Analysis flash message (showing Rating + Score) after submitting a joke:**

      ![AI Rating](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/assets/29249/0d4d31be-08b4-4284-a6e2-ecae1f63b77d)

* **Reflection:** We used the hostname `http://ai-service:5002` inside the web container. Docker Compose automatically creates a private network and a DNS entry so `ai-service` resolves to the correct container IP, which is why the web service can call it by name instead of a hardcoded IP. This setup means we can swap or scale services without changing application code—only configuration.

---

#### HW 10 (A16): The Deployment Spec
* **Date:** 2025-12-03
* **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/59 
* **Justification:** This implementation adds a proper `.dockerignore`, an entrypoint script (`boot.sh`) that automatically runs `flask db upgrade` on container startup, and a Postgres healthcheck so the web app only starts after the database is ready. It also switches the container to use Gunicorn for a more production-like server.
* **Reflection:** We added a script (`boot.sh`) to run migrations automatically at container startup. We couldn't just add `RUN flask db upgrade` inside the `Dockerfile` because that runs at **build time**, when the Postgres container is not running yet. The database must exist and be reachable at **runtime**, so the migration step has to happen when the container starts, not while the image is being built.

---

#### HW 11 (A16): Persisting the AI Analysis
* **Date:** 2025-12-04
* **Chosen PR:** https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/pull/61
* **Justification:** We chose this implementation because it cleanly extends the `Joke` model with `ai_rating` and `ai_score`, handles AI failures gracefully, and keeps the integration logic simple and well-documented. The migration was created and applied via Docker to ensure the Postgres schema matches the new model.
* **Reflection:** `flask db migrate` only generates a new migration script based on changes in our models—it **does not** change the actual database. `flask db upgrade` is the command that actually applies those migrations to the production database running in our Postgres container. In this assignment, `migrate` wrote the “add ai_rating and ai_score” change into a migration file, and `upgrade` applied that change so the new columns existed in the real `joke` table.

---

#### ICE 17: "The API Blueprint"
* **Date:** 2025-12-08
* **Roles:**
    * Repo Admin: `@github-shahshan`
    * Process Lead: `@github-ntuhl`
    * Dev Crew (API): `@github-perezand`
    * QA Crew: `@github-ytakte`, `@github-lelluri` 
* **Summary:** Created the `/api/jokes` endpoint that returns all jokes as JSON, including `id`, `body`, `timestamp`, `author_username`, and `ai_rating`. Installed and configured `flask-cors` so external frontends can safely call the API over HTTP.
* **Evidence:**
    * **Screenshot of the browser displaying JSON output from `http://localhost:5000/api/jokes`:**

      ![JSON](https://github.iu.edu/FA25-SE1-Team03-moj/FA25-SE1-Team03-moj/assets/29249/f8947e78-660e-4c82-8ab1-1beac435d995)

* **Reflection:** We had to manually loop through the `Joke` objects and build dictionaries because SQLAlchemy model instances are not JSON-serializable by default. They contain Python objects, lazy relationship proxies, and internal state that Flask’s JSON encoder doesn’t know how to turn into plain JSON. By explicitly constructing a list of simple dicts (with strings, numbers, and `None`), we control exactly which fields are exposed and ensure the data is in a format that `jsonify` can serialize correctly.

---
