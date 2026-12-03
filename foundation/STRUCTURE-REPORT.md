# SURNIA Foundation — Structure & Handoff Report

**Status: COUNCIL STAGED, NOT RUN.** The AI council on this question
was staged on Dec 2, 2026 and has **not convened** — its seats live
in Corey's Chrome on Gaius, which is offline. **There are no council
findings yet.** Sections 1–3 and 5 below are Corey's own record and
the council's charge, compiled from the staged council commons.
Section 4 is deliberately empty: it fills when the council reports.

- **Council commons (source of everything here):**
  `~/workspace/council/surnia-foundation-governance-2026-12/`
  (brief: `01-brief.md`; source packet: `00-source/01`–`06`;
  Ben skeleton: `99-synthesis/QUESTIONS-FOR-BEN.md`)
- **Compiled:** Dec 2, 2026, by Vesper, at Corey's request.
- Nothing in this report is legal advice, and nothing here is a
  council finding unless it lands in Section 4 after the run.

---

## 1. The question, in Corey's terms

SURNIA's rollout already assumes a built-in trigger: at some
threshold, Corey relinquishes ownership/control of SURNIA. He wants
a **contingency structure** tying that trigger to Cabot's adoption —
for example: if the Cabot Police Department adopts SURNIA, then
after X months the SURNIA Foundation forms (or control passes to the
Foundation), so the system ends up stewarded by the Foundation
rather than owned outright by the city or by Corey.

### The two fears

1. **"I don't want to give it to the city and it not become the
   foundation."** If the city adopts first and the foundation step
   is merely promised, the promise can die — a later council, a
   budget fight, or simple inertia — and the city holds the system
   with no independent steward, no trademark discipline, and no one
   whose job is the design's integrity.
2. **He doesn't want to hand it to the city while he's still
   building the foundation side.** Transfer too early and he loses
   the leverage to make the foundation real; transfer too late (or
   never) and the city is being asked to adopt a system whose
   long-term steward doesn't exist yet either.

### Live sub-questions (Corey, Dec 2, 2026)

- Does the oversight body — his Citizens Commission design — include
  **him**, and does he **vote** on it?
- Does **access control** transfer too, and when? (The access gate
  and dashboard are being built now; tonight Corey directed that he
  hold unrestricted admin — "god mode" — over access, transferable
  when he hands SURNIA off. See §2.)
- Or does the city get SURNIA first and **stand up its own
  council/commission later**, with stewardship following a city
  process instead of a pre-built trigger?

### What a good answer must specify (the council's charge)

- **What entity holds what**, asset by asset: the trademark, the
  official repo and signing keys, the stewardship body's governance,
  each deployment's operational control and data.
- **In what order**, against the adoption timeline (§2).
- **Trigger conditions** that are objective and checkable — adoption
  vote, pilot start, X months of operation, N additional adopting
  agencies — not "when ready."
- **If the foundation never forms:** who holds the mark then, and
  what stops quiet capture.
- **If the city adopts and then abandons:** reversion — what comes
  back, to whom, and what happens to the data.
- **Safeguards that bind successors**, not handshakes with current
  officeholders.

---

## 2. What's already settled (Corey's record — not up for debate)

From the council's source packet (`00-source/01`–`05`), decisions of
record the mechanism must be designed *inside*:

- **The code is AGPLv3, irrevocably** (decided Nov 27, 2026 —
  "no one can close it and sell it back"). Nobody — not Corey, not a
  foundation, not a city — can close it later. So there is nothing
  to "give" for the code itself: **the city runs its own instance
  under the license.** What governance can still move is only: the
  SURNIA™ trademark, the official repository and release/signing
  keys, the stewardship body's seats, and operational control of any
  given deployment.
- **Trademark held by the steward, Linux Foundation model.** The
  AGPL grants no rights in the name or the owl mark. The Stoic
  Opposition is the current steward and licensor; trademark
  permissions are to be administered by the **SURNIA Foundation** —
  a *working name* (directed Nov 28, 2026) for a stewardship body
  that is **not yet a formed legal entity** and whose name is not
  locked. Forks must rename. The mark is claimed with ™ only; **no
  filing until an attorney name-clearance check** is done.
- **Citizens Commission design (7 volunteers).** The Commission
  designs and oversees the system — retention rules, access rules,
  audit, public reporting. First meeting **first week of Feb 2027**;
  recommendations **June 2027**; implementation **Dec 1, 2027, only
  if the City Council separately authorizes it after a public
  hearing**. A limited pilot, if authorized, carries an automatic
  sunset.
- **Adoption timeline the mechanism must fit:** Dec 7, 2026 work
  session (voter-referral discussion) → Dec 21, 2026 vote to refer →
  Dec 22, 2026 filing with the Lonoke County Clerk for a Mar. 2,
  2027 special election (Ark. Code § 14-55-301(a)) → Commission
  seated Feb 2027 → recommendations June 2027 → possible
  implementation Dec 1, 2027.
- **Tiered judicial-authorization framework must survive every
  transfer** (sponsor draft, Nov 19, 2026 — not introduced, not
  adopted): Tier 1 hot-list alerts and Tier 2 contemporaneous
  queries need no prior authorization; Tier 3 historical searches
  require a prior warrant or court order on probable cause; 48-hour
  emergency exception; two-key technical enforcement;
  no-circumvention rule. A transfer that quietly weakened the tiers
  would defeat the design.
- **The three-key MOU model** for external/hot-list access (per the
  ACIC position confirmed Nov 25, 2026 and SURNIA's external-access
  spec): a city-run, no-vendor system can receive the state hot-list
  file under an ACIC MOU — policy, not statute; the list is emailed
  4×/day; no live feed, no CJIS; plate reads are not CJI.
- **Access god mode — Corey, transferable** (directed Dec 2, 2026,
  20:32 CT, while the access gate/dashboard is being built): Corey
  holds unrestricted admin over the access system — grant/revoke
  across all builds, per-account 2FA toggles, no approval friction —
  and the role is **transferable**: he keeps it until he hands it to
  a successor (the Foundation handoff), as one deliberate, logged
  admin action. God mode removes friction, not accountability: every
  action is audit-logged. Whether and when this control passes with
  stewardship is one of the questions in §1.
- **Preference order (public, settled):** (1) the city-controlled
  plan with a Citizens Commission; (2) Mickey Spillane's total ban —
  a genuine second choice; (3) never the third-party status quo.
  Corey is **not** anti-ALPR; he opposes a third party performing a
  law-enforcement function without oversight.
- **Retention posture (settled):** mobile/dash cameras hotlist-OCR
  only, storage preferred OFF; stationary cameras may store reads
  under bounded retention (~14 days). (Dec 2, 2026: storage is now a
  per-device mode — hotlist-only or store-all with encrypted records
  and plate-crop stills under the same retention.)

---

## 3. The structural options on the table

These are the options **as framed in the staged council brief** for
the seats to evaluate — presented neutrally. They are *not*
findings, and no option is recommended yet. The brief also charges
every seat with naming the failure modes of the "obvious" mechanisms
(outright gift, foundation-first, personal ownership with a promise,
a bare contractual promise) against Corey's two fears.

### Option A — License only; no transfer of anything

The city adopts and runs its own instance under the AGPL, exactly
as any adopter may. The trademark, repo, signing keys, and
stewardship stay with The Stoic Opposition indefinitely; the
Foundation remains a working name unless and until Corey forms it
on his own timeline.

- *For:* nothing to unwind; no promise that can die; Corey keeps
  full leverage; the code needs no transfer at all.
- *Against:* the steward never becomes independent of Corey
  personally — the very outcome Fear 2 worries about, deferred
  rather than solved; a city adopting at scale may reasonably ask
  who the permanent steward is.

### Option B — Trademark + stewardship transfer on a defined trigger, with reversion

Stewardship (trademark, official repo, signing keys, the
Foundation's governance) passes from The Stoic Opposition to the
formed Foundation when an objective trigger fires (e.g., a Cabot
adoption vote, pilot start, or X months of operation). If the
Foundation never forms by a stated deadline, the transfer does not
happen — and if a formed Foundation dissolves or abandons the mark,
stewardship **reverts** to The Stoic Opposition rather than
drifting.

- *For:* directly answers Fear 1 — the foundation step is an
  instrument, not a promise; answers Fear 2 — nothing moves until
  the trigger, so Corey keeps leverage while building.
- *Against:* the most legally intricate option — triggers and
  reversions against a city and across elections are exactly the
  load-bearing questions only an Arkansas municipal attorney can
  answer (§5).

### Option C — Adoption + X months → the Foundation forms

The trigger runs the other way: Cabot's adoption (plus a defined
period of operation) *causes* the Foundation to be formed, with
stewardship passing to it on formation. This is the example in
Corey's own framing of the question.

- *For:* the Foundation is born with a real deployment to steward,
  not as an empty shell; formation is tied to the event that makes
  stewardship necessary.
- *Against:* between adoption and formation, the city operates
  while the steward is still Corey/The Stoic Opposition — the gap
  Fear 2 names; and formation deadlines can slip unless the
  instrument binds someone to act.

### Option D — City first; the city stands up its own council/commission later

Cabot adopts under its own authority and creates its oversight body
through its own process (ordinance), with stewardship questions
deferred to that body's recommendations.

- *For:* uses the city's own legitimate process; the Citizens
  Commission design already assumes a city body doing oversight of
  the *deployment*.
- *Against:* this is Fear 1 in its purest form — the foundation
  step becomes a future council's discretionary promise, with no
  independent steward, no trademark discipline, and no one whose
  job is the design's integrity if the promise dies. (Note the
  distinction the council must keep straight: a city commission
  oversees a *deployment*; the Foundation stewards the *system* —
  name, repo, releases. Option D answers the first and leaves the
  second open.)

---

## 4. Council findings — PENDING

**The council has not run.** The seats (ChatGPT, Claude ×2,
DeepSeek, Gemini, Merlin, Qwen) work in Corey's Chrome on Gaius,
which is offline tonight (Dec 2, 2026). The council convenes when
Gaius wakes. Nothing below this line is a finding until the run
completes; no internal pass will be substituted for the council.

### ChatGPT — _awaiting the council run (Gaius offline)_

### Claude (seat 1) — _awaiting the council run (Gaius offline)_

### Claude (seat 2) — _awaiting the council run (Gaius offline)_

### DeepSeek — _awaiting the council run (Gaius offline)_

### Gemini — _awaiting the council run (Gaius offline)_

### Merlin — _awaiting the council run (Gaius offline)_

### Qwen — _awaiting the council run (Gaius offline)_

### Synthesis (convergences, dissent, recommended mechanism) — _awaiting the council run_

---

## 5. Questions for Ben Hooper — skeleton

Carried in from the council commons
(`99-synthesis/QUESTIONS-FOR-BEN.md`). **Status: SKELETON — not
filled, NOT sent.** Vesper fills it from the seats' findings after
convergence; each question will state which seat mechanism depends
on it and what changes depending on the answer. Corey decides what,
if anything, goes to Ben. (Context only: Corey is also calling
Reese Owens, a lawyer friend, about possible pro bono help on the
SURNIA / Civic Suite questions — a separate channel, not a
substitute for the city attorney's answers where the city is the
counterparty.)

**A. Entity formation and holding**
1. _(forming the stewardship body — nonprofit form, timing, who may
   form it)_
2. _(what the body may hold: trademark, repository, signing keys,
   funds)_

**B. Municipal authority**
1. _(may the City of Cabot accept a conditional transfer / adopt
   under a trigger instrument? What form — ordinance, resolution,
   MOU, contract?)_
2. _(can a trigger or reversion clause bind a future council?)_

**C. Records, FOIA, and data**
1. _(records and FOIA exposure of a city-run system's data under
   each proposed holding structure)_
2. _(what happens to operational data on abandonment/reversion?)_

**D. Conflicts and the donor's seat**
1. _(Corey is a sitting council member and the system's
   creator/steward — what must be disclosed, recused, or structured
   around for the transfer and any vote touching it?)_

**E. Trademark and naming**
1. _(name clearance for SURNIA — already owed; sequencing against
   any foundation formation)_

**F. Enforcement**
1. _(if a trigger fires and a party refuses to perform, what is the
   remedy, and who has standing?)_

Also already outstanding with Ben (separate thread, not this
council): his answers to Corey's Nov 24 package of 22 ALPR
questions, and the two legal checks in Corey's Dec 2 reply (the
non-renewal-notice mechanism; the ban's scope — third-party control
vs. software the city buys and runs itself).

---

## 6. What happens next

1. **Gaius wakes → the council convenes** (one council at a time,
   per standing discipline; this one is staged and first in its
   queue when the machine is reachable). The Drive mirror of the
   commons is created at dispatch so the seats can read the packet.
2. **Findings fill §4** — each seat's mechanism, its failure-mode
   analysis of the other options, and its attorney questions;
   dissent recorded, not smoothed. The synthesis names where the
   seats converged and recommends a mechanism.
3. **§5 fills from the seats' questions**, traced to the mechanisms
   that depend on them.
4. **Anything legal goes to Ben** — on Corey's word only; nothing
   is sent to Ben from the council itself.
5. This report and the companion Space ("SURNIA Foundation —
   Structure & Handoff") are **updated in place** when the findings
   land, so the pending sections never read as final.

---

*Sources: council commons `~/workspace/council/surnia-foundation-governance-2026-12/`
(`01-brief.md`, `00-source/01`–`06`, `99-synthesis/QUESTIONS-FOR-BEN.md`);
Corey's access god-mode direction, Dec 2, 2026, 20:32 CT.*
