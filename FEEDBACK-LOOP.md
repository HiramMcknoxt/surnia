# The SURNIA feedback loop

Corey directed this on Dec 2, 2026 (21:10 CT): *"Include a way for people to
provide feedback and share data to help train. Ingest that daily and create
recursive feedback loop to improve."*

The loop exists so testing compounds: every round of tester reports makes the
next build measurably better, and the measurement is what decides the tuning —
not impressions.

## The cycle

1. **Testers report.** Invited testers use the feedback form (linked from the
   public tester page, the repo, and the testers' Space): what worked, what
   didn't, and — optionally — a misread report (plate as it actually reads,
   what SURNIA read, conditions). A still or plate crop is shared by emailing
   it to feedback@autviam.net with the plate text in the subject line (the
   form itself cannot take uploads — a Google Forms API limit, worked around,
   not hidden).
2. **Daily ingestion (automatic).** The `surnia-feedback-ingest` cron job runs
   daily at about 07:30 America/Chicago. It pulls new form responses and any
   emailed stills since the last run, appends the responses to
   `feedback/INBOX.md`, files stills into `feedback/labeled-intake/<plate-text>/`
   under the ground-truth label (deduped by file hash), and writes a one-paragraph
   digest to `feedback/DIGEST.md` — themes, new labeled-still count, misread
   patterns. The digest flags whenever new labeled stills arrived. The job
   ingests and digests only; it never edits shipping code.
3. **Into the eval corpus.** Flagged stills are absorbed into the Arkansas eval
   corpus at `~/workspace/surnia-ocr-test/`, labeled by their ground-truth plate
   text, alongside the existing 43-photo set.
4. **Eval re-runs.** The eval harness re-measures each build on the enlarged
   corpus: exact-read rate per build and per plate, character accuracy, and
   where the Decider's candidates stand. Results land in the corpus results
   files, dated, next to the earlier runs.
5. **Patterns become build notes.** Recurring misreads (a character confusion,
   a lighting condition, a distance) are written up as tuning/build notes in
   the digest and the build lane's notes — proposed changes, reviewed by Corey.
6. **Next build ships; testers test it.** The cycle repeats against the new
   build, and the eval numbers say whether it actually improved.

## Who does what

- **Ingestion + digest:** automatic (the daily cron job).
- **Corpus absorption, eval re-runs, build changes:** Vesper / the build lane,
  reviewed by Corey. Nothing a tester submits changes shipping code on its own.
- **Access:** unchanged — the running builds stay behind the per-person
  approved sign-in gate; feedback is a separate, voluntary channel.

## Privacy constraints (settled — do not bend)

- **Voluntary, invited testers only.** Sharing data is opt-in, every time.
- **Own plates only.** Testers share only plates they own or are authorized to
  share — their own vehicles or test plates. No third-party plates, no plates
  collected from the street, and **no hotlist data, ever**. This is a
  testing-improvement channel, not a collection channel — the same oversight
  line SURNIA itself is built on.
- **Private destination.** Submissions go to Corey's private workspace
  (`~/workspace/noctua-1.0/feedback/`) and are never published as-is.
- **Purpose-limited.** Shared reads and stills are used only to evaluate and
  improve SURNIA.
- **Demo and production builds stay off the internet.** There is no feedback or
  upload mechanism inside the demo (Kincade) or production scanner builds — no
  INTERNET permission, no upload path. The feedback channel lives on the web
  and tester surfaces only. The standalone OCR tester remains the only app lane
  where opt-in data sharing was ever approved (Dec 1, 2026), and it is not
  changed by this loop.

## Pieces

| Piece | Where |
|---|---|
| Feedback form | https://docs.google.com/forms/d/e/1FAIpQLSer4q-Q_HsB8h6-zTBeBKmFPIAZYK39gAKloFSl02wODgmi2Q/viewform (form ID `1vBp9MAB0c5w0bwWnyndkIlZgWX72irLy0P8rFyWtkB4`) |
| Stills by email | feedback@autviam.net — plate text in the subject line |
| Tester page link | https://thestoicopposition.com/surnia-tester.html — "Try it" button row + "Help it get better" section |
| Repo pointer | `FEEDBACK.md` at the repo root (github.com/HiramMcknoxt/surnia) |
| Inbox / digest / intake | `~/workspace/noctua-1.0/feedback/` (`INBOX.md`, `DIGEST.md`, `labeled-intake/`) |
| Daily job | cron `surnia-feedback-ingest`, daily ~07:30 America/Chicago |
| Eval corpus | `~/workspace/surnia-ocr-test/` |

## For the friends-testing Space (section text, ready to paste)

> **Send feedback / share a test read**
> Testing only improves SURNIA if what you see comes back. Report what worked
> and what didn't — and if a read missed, share it: the plate as it actually
> reads, what SURNIA read, and the conditions. Labeled examples are what the
> next build is measured against.
> Form: https://docs.google.com/forms/d/e/1FAIpQLSer4q-Q_HsB8h6-zTBeBKmFPIAZYK39gAKloFSl02wODgmi2Q/viewform
> To share the photo itself, email the still to feedback@autviam.net with the
> plate text exactly as it reads in the subject line.
> One rule: only plates you own or are authorized to share. Submissions go to a
> private workspace, are used only to evaluate and improve SURNIA, and are
> never published as-is.

*(As of Dec 2, 2026, the friends-testing Space from tonight's package work does
not exist yet, so this section lives here until it does — add it verbatim when
the Space is built.)*
