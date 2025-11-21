# HW 7: Pragmatic Engineering - 12-Factor App Analysis

This report looks at five different 12-Factor App rules. For each rule, we give:
- A short summary of the rule
- A real example where breaking the rule is actually a smart decision
- Why that decision makes sense in context
- The trade-offs and risks
- A "forward-thinking" path for how the app could move closer to the 12-Factor ideal in the future if it needs to scale

---

## 1. Rule III - Config (Store config in the environment)  
**Author:** @github-ytakte

### The Rule
Rule III: **Config** says that configuration which varies between deployments (like database URLs, API keys, and secrets) should be stored in the environment, not hard-coded or checked into the repo. The idea is that the same code can be deployed to different environments (dev, staging, prod) just by changing environment variables, not editing code. :contentReference[oaicite:0]{index=0}

### The "Good" Violation
Imagine a **small, offline desktop tool** for a three-person accounting team. It's a Python app frozen into an EXE with PyInstaller. The app talks to a local SQLite database file (`data.sqlite`) that always lives next to the executable.

Instead of reading the database URL or file path from environment variables, the config is stored in a **single `config.ini` file** right next to the app. The accountant who maintains it can open that file in Notepad and change things like the "data file location" or "output folder" without knowing anything about environment variables or deployment pipelines.

### The Rationale (The "Why")
For this team, environment variables are overkill:

- There is **only one deployment**: a shared office PC or a couple of laptops.
- They **don't use servers or containers**, just local Windows machines.
- The person who maintains the app is not a developer; they are more comfortable editing a simple config file than messing with OS-level environment variables.

Storing config in `config.ini` is a pragmatic choice here. It keeps everything visible in one place, easy to back up, and easy to copy to a new machine.

### The Trade-off
By breaking the rule and not using environment variables, the team gives up:

- **Easy scaling**: if one day they want to host this app on a web server or in the cloud, the config approach may need to be refactored.
- **Security separation**: secrets (if any) might sit in plain text in the config file, which is riskier than using environment variables or a secrets manager.
- **Standardization**: new developers joining later might expect 12-Factor-style config and be surprised.

Today, this is fine, but if the app grows or moves to a server, this design becomes a limitation.

### The "Forward-Thinking" Path (Bonus)
To avoid painting themselves into a corner, they could:

- Keep using a config file **but** structure the code so that all configuration is loaded through a small helper like `load_config()`.
- Inside `load_config()`, first **check environment variables**, and if they are not set, fall back to `config.ini`.
- If they ever move this app onto a server or Docker, they can just **set environment variables there** and skip the file, without changing application logic.

This way, they solve today’s problem (non-technical users editing config easily) while keeping a clear path to a 12-Factor setup later.

---

## 2. Rule IV - Backing Services (Treat backing services as attached resources)
**Author:** @github-shahshan
### The Rule
Rule IV: **Backing services** says that things like databases, caches, message queues, and email services should be treated as **attached resources** — the app should not care if the database is local or remote, or if it's MySQL today and PostgreSQL tomorrow. Connection details belong in config, not hard-coded assumptions about "the one database on this machine." :contentReference[oaicite:1]{index=1}
### The "Good" Violation
Consider a **single-user scientific lab tool** that runs on one dedicated workstation in a research lab. It uses **a local PostgreSQL instance** installed on the same machine and talks to `localhost:5432` using a hard-coded connection string in the app.
The app is only used on that one workstation. It collects data from lab instruments plugged into that computer. There's no plan (for now) to run multiple copies or access it over the network.
### The Rationale (The "Why")
Treating the database as a "baked-in" part of the machine is actually pragmatic here:
- The lab **does not have a full-time DevOps team**; asking them to manage separate "resource URLs" per environment is overkill.
- The workstation is **physically secured** in the lab; everything runs on that one box.
- Hard-coding `localhost` Postgres simplifies setup: install the app, install Postgres, done. No surprise extra connection-level config.
For this narrow use case, putting effort into making the database swappable or externally configured would add complexity without clear benefit.
### The Trade-off
By treating the DB as a fixed local dependency instead of an attached resource, they give up:
- **Easy migration**: moving the database to a new server later will require code changes, not just config changes.
- **Scaling**: they cannot easily move to multiple app instances sharing a managed cloud database.
- **Resilience**: all eggs are on one machine. Hardware failure means both app and data are down.
These risks are acceptable as long as the “one workstation” assumption holds, but become serious if the project grows.
### The "Forward-Thinking" Path (Bonus)
They can hedge their bets by:
- Wrapping the DB connection setup in a small function that **reads connection info from config**, not from scattered literals.
- Today, that config might still say `host=localhost`, `port=5432`, but it’s at least one place to change later.
- Avoid writing SQL that relies on weird local-only behavior, and keep DB access in a single layer (e.g., a "repository" module).
If the lab later wants to migrate to a managed Postgres instance or a shared server, they can update configuration and perhaps a small DB layer, not the entire app.

---

## 3. Rule V - Build, Release, Run
**Author:** @github-lelluri
### The Rule
Rule V: **Build, Release, Run** says that deployment should be a clean pipeline with three separate steps:
1. **Build** - turn source code into a build artifact.
2. **Release** - combine that artifact with config to make a release.
3. **Run** - run that release in production. :contentReference[oaicite:2]{index=2}
The key idea is that you don't modify code or config "live" on a running system.
### The "Good" Violation
A clear "good" violation is a **single-player indie game** during active development. The small studio uses a live-edit workflow inside the game engine:
- Designers and devs open the Unity/Unreal editor.
- They tweak game scripts, assets, balance numbers directly in the editor while the game is running in "Play" mode.
- Sometimes they even ship **small patches** by directly copying updated scripts or asset bundles onto players' machines, without a formal "build–release–run" pipeline.
This clearly mixes build, release, and run, but it's common in early-stage game development.
### The Rationale (The "Why")
For this team, strict separation would slow them down:
- Rapid iteration is crucial; being able to **change things while the game is running** is a huge productivity boost.
- They may not need multiple environments (dev/staging/prod). Often there's just "dev build" and "public build."
- Their main concern is **game feel and fun**, not cloud-native deployment.
This violation is pragmatic for a small game team because it maximizes learning speed and reduces overhead while the game is still evolving.
### The Trade-off
However, they give up:
- **Repeatability**: if changes are made directly on a running system or patched manually, it can be hard to reproduce the exact state later.
- **Auditability**: there is no clear history of what change went into which "release."
- **Automation**: it's harder to automate testing, rollbacks, or blue/green deployments when there's no clear "build artifact" and "release" concept.
If the game grows into a live-service MMO or needs frequent online updates, this approach becomes dangerous.
### The "Forward-Thinking" Path (Bonus)
They could introduce some discipline without losing their fast iteration:
- Keep the **rapid engine workflow** for development, but make sure all changes land in version control.
- Define a lightweight build script that produces a **named release** (e.g., `build-2025-11-20_v17`).
- Use a simple release log or tag in Git to record which commit produced which build.
- For live service or multiplayer modes, always deploy from a **build artifact**, not from ad-hoc patches.
This way they keep their fast feedback loop but are better prepared if the game becomes a long-term, live-operated product.

---

## 4. Rule X - Dev/Prod Parity
**Author:** @github-perezand
### The Rule
Rule X: **Dev/Prod parity** says development, staging, and production should be kept as similar as possible in terms of code, dependencies, and environment. The goal is to avoid the classic "it works on my machine but not in production" problem. :contentReference[oaicite:3]{index=3}
### The "Good" Violation
Imagine a **small internal reporting tool** for a big company's finance team:
- Developers work on macOS or Windows laptops using **SQLite** for convenience.
- Production uses a big **Oracle** database inside the corporate network with strict security and slow access.
- The dev environment is intentionally "lighter" and faster than production because getting full Oracle access on every laptop would be painful, expensive, and require lots of approvals.
So dev and prod are **not** similar: different databases, different performance characteristics, and sometimes different schemas.
### The Rationale (The "Why")
For this company, violating Dev/Prod parity is a trade they accept:
- Giving every dev a full Oracle environment is too costly and slow.
- The reporting tool is not customer-facing; downtime is annoying but not catastrophic.
- Developers can move faster locally with SQLite and only test on Oracle in a shared staging environment later.
This lets them keep development friction low while still respecting corporate security policies.
### The Trade-off
By doing this, they accept some clear risks:
- **Subtle bugs** that appear only on Oracle (different SQL dialect, transaction semantics, indexing behavior).
- **Performance surprises**: what is fast on SQLite might be slow on Oracle with huge datasets.
- More time spent debugging environment-specific issues late in the process.
The team saves time early but may pay for it later in production issues.
### The "Forward-Thinking" Path (Bonus)
To make this less risky:
- Use an ORM or database abstraction layer to reduce vendor-specific SQL.
- Maintain a **staging environment** that is as close to production as possible, and test there regularly.
- Add automated tests that run against Oracle on CI (even if they're slower) for critical queries.
They still violate Dev/Prod parity day-to-day, but they keep a clear path to higher parity (and fewer surprises) as the tool becomes more important.

---

## 5. Rule XI - Logs
**Author:** @github-ntuhl
### The Rule
Rule XI: **Logs** says that an app should treat logs as **event streams** and write them to stdout (the console), letting the platform or log system collect and store them. The app itself should not try to manage log files or rotate them. :contentReference[oaicite:4]{index=4}
### The "Good" Violation
Consider a **standalone desktop design tool** used by a freelance graphic designer:
- The app writes a **local `app.log` file** in the user’s home directory.
- When something goes wrong, the designer emails that log file to the developer.
- There is no central logging service, no containers, and no cloud infrastructure.
This clearly violates the "logs to stdout, let the platform collect" rule, but for a single-user desktop app, it makes sense.
### The Rationale (The "Why")
For this situation:
- There is **no "platform"** like Kubernetes or Heroku that can aggregate stdout.
- The user and developer both understand the idea of "a log file" that can be attached to an email.
- The cost of setting up a remote logging service for one desktop app is unnecessary.
Writing to a local file is the simplest, most practical option.
### The Trade-off
However, this approach gives up:
- **Centralization**: if the app ever gets thousands of users, logs scattered across laptops are basically unusable for monitoring.
- **Real-time monitoring**: the developer only sees logs when users report issues.
- **Durability**: users might delete logs accidentally; there is no guaranteed retention policy.
This is okay for a small app with a small user base, but problematic if the app grows.
### The "Forward-Thinking" Path (Bonus)
To stay flexible:
- Use a proper logging framework (e.g., Python `logging`) instead of bare `print()` statements.
- Configure the logger to write to a local file today, but keep the handler configurable.
- In a future "pro" or cloud-connected version, they can swap the handler to send logs to a remote service (e.g., via HTTP) without changing application code.
This keeps today’s simple setup but makes it much easier to evolve into a 12-Factor-style log stream later.
---

## Team Reflection
As a team, our main takeaway is that the 12-Factor App rules are **excellent defaults for cloud-native SaaS apps**, but they are not sacred laws for every situation. For small tools, desktop apps, lab software, or internal scripts, breaking the rules can be a smart, pragmatic choice as long as we understand the trade-offs and keep a path open to evolve the design if the system needs to scale or become more critical in the future.
