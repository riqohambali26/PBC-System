# Run the Fiscorex drip as a routine on claude.ai

Goal: a fresh Claude session starts every day, sends whatever is due through Wawai Mail, and saves progress to this repo. It no longer depends on the long-running session.

I have not seen the routines screen, so button names below may differ slightly. Follow the order, not the exact labels.

## Steps

Only needed if you move off the session trigger to a claude.ai routine; the steps below set that up. Steps 8 and 9 are the safe way to switch.

1. Open claude.ai and go to **Routines** (scheduled tasks). Choose **New routine**.
2. **Name:** `Fiscorex drip daily run`.
3. **Schedule:** daily at 15:17 UTC. Pick your own time zone in the screen if it offers one (15:17 UTC is about 8:17 am Pacific / 11:17 am Eastern). Weekdays only is fine if you prefer; the schedule catches up on missed days.
4. **Repository:** add `riqohambali26/pbc-system` with permission to push, on branch `claude/inspiring-brown-p166g9`. The routine reads and saves `drip-state.json` there.
5. **Connectors:** turn on **Wawai Mail**. This is the part that cannot be done from inside a Claude Code session. Without it the routine cannot send.
6. **Prompt:** paste everything under "Prompt to paste" below.
7. **Permissions:** allow the routine to run without asking for approval (auto or "always allow"), otherwise it will wait for you to click.
8. **Test first, without sending:** use **Run now** (or "Run with message") and add the words `DRY RUN` to the message. The routine should report four things and send nothing: the repo and last saved step, whether Wawai answers, whether it can save to the repo, and which steps are due today. If any of those fails, fix it before going on.
9. **Switch off the old daily task** so both do not send. Tell Claude in the long-running session: "disable the old drip task". Until then, keep the new routine paused.
10. **Turn the routine on.** Check `drip-state.json` in the repo the next morning: new entries with today's date mean it worked.

## Things to know

- Credit: Wawai shows $0 with 1,000 free sends. If a send is refused for credit, the routine stops and says so. Add credit in Wawai before then.
- Each run saves a line per step to `drip-state.json`. A run that cannot save sends nothing, so a step is never sent twice.
- Failed addresses are only reported (`invalid-emails.csv`, not in the repo, so it lives on the long-running session's disk). They are never emailed again.
- Stop the campaign any time by pausing the routine.

## Prompt to paste

Daily Fiscorex drip run (the user said "go" on 2026-10-27). Repo riqohambali26/pbc-system, branch claude/inspiring-brown-p166g9, folder "Fiscorex/Emails/Drip Campaign" (clone to /home/user/PBC-System and check out the branch if missing). Read WAWAI-AUTOMATION.md and drip-state.json there first. Before sending anything run `git push --dry-run`; if it fails, send nothing and report.

DRY RUN: if the message that started this run contains DRY RUN, send nothing, import nothing, commit nothing. Report only: the last entry of "done", whether Wawai select_account works, whether `git push --dry-run` works, and the output of `python3 -I due.py`. Then stop.

1. Run `python3 -I due.py` (prints group, step index i, day, due date for every step due today or overdue and not in "done", oldest first). "done" is the source of truth. Only if due.py prints a CHECK line (a step is overdue, or a send is already recorded today), call list_active_campaigns (large output: read the saved file with python) and confirm no campaign for that group and step already went out, so a cut-off run never double-sends.
2. Select Wawai account f723af01-f6f2-4edf-b3a6-9f1b0161273b (select_account) before any Wawai call. from_name is "John Krowiak". Then run list_segments and check the group Excluded has 5 contacts; if it is missing or smaller, send nothing and tell the user.
3. Odd i = send EMAIL-((i+1)/2). Get HTML and subject with `python3 -I to_wawai.py <email-NN-file>` (stdout = HTML; first stderr line = subject). The FIRST EMAIL-01 send of a group goes to the whole group Drip-gg. Every later main send goes to delivered contacts only: the group's first EMAIL-01 campaign recipients (delivered=true) minus anyone whose clicked_links contain "unsubscribe" in ANY campaign of that group in "done", and minus the Wawai groups Unsubscribed and Excluded (never email anyone in either); import them with import_contacts into a fresh group Drip-gg-OK-<i>. preview_campaign(native), check recipient_count matches, then confirm_send with that HTML.
4. Even i = resend EMAIL-(i/2) (for the Day 3 EMAIL-01 resend use the "resend:" subject) only to non-clickers: get_campaign_recipients (all pages) for that group's previous send; contacts with delivered=true, no clicked link containing "calendly" and none containing "unsubscribe", and not in the Wawai groups Unsubscribed or Excluded, go into a fresh group Drip-gg-NC-<i>; then preview_campaign and confirm_send with the same HTML. Skip if nobody qualifies. If more than 25% of the previous send's delivered contacts are marked clicked, mail scanners are probably clicking links: still resend to non-clickers, but tell the user.
5. The day after a group's first EMAIL-01 send, contacts in that group with no delivered=true record go into invalid-emails.csv (report only; do not use Email 2). That file and drip-contacts.csv must never be committed. When a campaign report shows an unsubscribe click, add that contact to the Wawai group Unsubscribed with import_contacts.
6. Immediately after each confirm_send succeeds, append {group, day, date, campaign_id, recipients, segment} (segment = the Wawai group the send went to) to "done" in drip-state.json, then git add, commit and push (message ends with the Co-Authored-By and Claude-Session lines).
7. If a send fails (for example not enough Wawai credit), do not retry; record it as blocked in drip-state.json and say so plainly. If nothing is due, stay silent. Final message: one or two lines.
