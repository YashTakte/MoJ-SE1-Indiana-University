#### ICE 1: MoJ Kickoff - Repo & Round-Trip Sync
* **Date:** 2025-10-20
* **Team Members Present:** @Yash, @Shahetha, @Lokesh, @Nolan, @Andrew
* **Roles:**
  * Repo Admin: @Yash
  * Process Lead: @Yash
  * Dev Crew: @Shahetha, @Lokesh, @Nolan, @Andrew
* **Summary of Work:** Created the repo. The Process Lead pushed the test scaffold (Sync 1).
  The Dev Crew locally verified pytest and lask run *before* pushing pp.py.
  Completed a final round-trip sync (Sync 2).
* **Evidence & Reflection:** In Part 5, the Dev Crew manually ran pytest to get local evidence.
  This process relies on trust. What is the professional risk of relying on every engineer
  to remember to run tests, and how does this build the case for automation (CI)?
  **Answer:** When teams rely on memory/trust, tests can be skipped under time pressure,
  allowing regressions into main. CI runs tests on every push/PR and blocks merges on failures,
  reducing risk and protecting team velocity.
