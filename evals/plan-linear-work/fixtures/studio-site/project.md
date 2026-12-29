# Project: Move the studio site to the new host

Summary: Migration

Description:

Phase 1 is complete and Phase 2 is underway. This was originally going to include a redesign, then it didn't, then
Dana decided on 4 May to leave the redesign out for good. Commit 9f2c1ab moved the build. 14 of 14 checks passed, then
11 of 14, then 14 of 14 on the third run. Agents must not recreate the staging project. The old host's contract ends
30 June, and after that the site goes offline, so the move has to finish before then. Priya owns DNS and can only change
it on Mondays. Commit 77d0e41 fixed the redirects. Reviewed by two models. The rollback plan is in docs/rollback.md.
The next step is to move the images, then switch DNS. Merged is not the same as released. No regressions are claimed.
