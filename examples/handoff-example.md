# Home server heat / media server tuning + DB repair (2026-12-21)

## Done
- Cause of the 83.8C temperature alerts (02:14-05:07): media server scheduled tasks, not the fan.
- Chapter thumbnails, loudness and music analysis set to never.
- Media server database was corrupt; repaired with the vendor repair tool. Final integrity check PASS.
- 15:09 repaired database files swapped in (checksums verified), service up, watch history present.

## Open
1. Next scheduled database backup succeeds -> check the log after the next maintenance window (02:00-05:00).
2. 08:00 overnight temperature report -> then decide whether to keep deep media analysis on.
3. Cleanup: repair work directory and pre-repair copies, after the owner confirms.

## Next
Verify the media server after the database swap: item counts, watch history, error log.

## Resume prompt
Resume home server / media server work from ~/.hermes/notes/server-media-20261221.md: verify the media server after the DB swap (counts, watch history, log), then review the 08:00 overnight report.
