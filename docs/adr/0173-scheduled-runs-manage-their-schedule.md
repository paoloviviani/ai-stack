# ADR 0173: Scheduled runs plan a later check, or stop their schedule

- **Status:** Accepted (owner, 2026-12-25: scheduled actions "should be able to create/renew/stop themselves (e.g. if something was supposed to be finished and it's not, so a new check later is needed)", and "Same for agents schedules"). The limits below were chosen while designing. Built in Cerea #902 (merged 2026-12-25 after the 0.100.0 tag, not released).
- **Backlog:** C410.
- **Builds on:** ADR 0147 (chat tool permissions), ADR 0123 (Allow is allow), ADR 0156 (what the reviewer reads).

## Context

A chat's run that found its job unfinished could only say so. A coding session's could make a new schedule, usually with a card. The next look was the timetable's, or never for a schedule that runs once. Nobody watches a run, so a card for "look again in an hour" would not be answered in time.

## Decision

1. **A run can plan one extra run of its own schedule**, 15 minutes to 30 days ahead, with a note for it. Without "Stop after", it must come before the next timetable run. Planning again replaces the earlier plan.
2. **A run can switch its schedule off.** A chat's run gives a reason the user reads; a coding session's pauses or deletes its schedule, without one.
3. **Neither asks, in any permission mode**, unless the computer's own limits ask or refuse. Both only repeat or end what the user already set up: the prompt, target, permission mode and timetable cannot be changed this way.
4. **At most 20 extra runs in a row.** The count starts again when the timetable runs or the user edits the schedule. An extra run does not count towards "Stop after".
5. **A check that could not look** (chat or session busy, computer offline, no access) is tried again 15 minutes later, or with the next timetable run if that is sooner. Each try counts towards the 20.
6. **The note is a model's text.** It is never counted as the user's own words. A coding session on stricter permissions than its schedule's cannot leave one, because the next run would act on it with more permissions.
7. **Making another schedule is an acting tool.** This is new for a chat's run, which may do it only when its schedule is on Allow (where the administrator offers Auto instead, the reviewer decides). A schedule made by a run cannot make more: a chat's run is not offered the tool, a coding session's asks as before (a schedule on Allow runs its session on Auto, ADR 0109, so the user's reviewer may answer). The runs of one chat schedule keep at most 3 running.
8. **The user wins.** Switching the schedule off or changing its timetable cancels a planned check, and a schedule the user switched off stays off.
9. **No new setting.**

## Alternatives considered

- **Let a run edit its own timetable.** It would change what the user set up, and an "every 15 minutes" left behind has no end.
- **Let a run make a new one-time schedule for the check.** Coding sessions could already do it. It leaves a trail of schedules, loses the link with the first one, and can multiply.
- **Ask with a card.** Nobody is there to answer.

## Consequences

- An unattended schedule can cost up to 20 more runs for each run of its timetable.
- With the computer offline, the 20 tries end after about 5 hours. The history shows each try.
- A computer with an older galopin has no such tool, and its runs are not told about it.
