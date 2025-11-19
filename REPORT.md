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



---

## Team Reflection
As a team, our main takeaway is that the 12-Factor App rules are **excellent defaults for cloud-native SaaS apps**, but they are not sacred laws for every situation. For small tools, desktop apps, lab software, or internal scripts, breaking the rules can be a smart, pragmatic choice as long as we understand the trade-offs and keep a path open to evolve the design if the system needs to scale or become more critical in the future.
