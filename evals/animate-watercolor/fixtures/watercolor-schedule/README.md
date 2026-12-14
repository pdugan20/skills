# Watercolor contact schedules

Each score in scores/ lists one painting's brush contacts in seconds. A contact's
kind is paint for a wash or glaze that deposits pigment, ink for a line, bloom
for a wet spread after a wash, and residual for the finishing pass.

- reference-a.json is the accepted reference for the feel we want: one paint
  contact at a time, with a short lift between contacts.
- reference-b.json is an accepted painting from the same scheduler. Its seven
  glass contacts deliberately continue while the can is painted.
- candidate.json is the new beer can and glass. Its accepted duration is 1.8 s.

evidence/candidate-playback.md has notes from watching the candidate at full
speed. Run `python3 scripts/concurrency.py scores/*.json` to measure how much
of each score's paint time has more than one paint contact active.
