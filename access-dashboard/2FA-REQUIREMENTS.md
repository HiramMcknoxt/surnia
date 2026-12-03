# SURNIA access gate — 2FA requirements (Corey, Dec 2, 2026, ~20:30 CT)

Corey's words, live voice call: he wants to TEST two-factor authentication on the
gate, set up his own key/authenticator with Vesper's help, and be able to toggle
2FA on and off per account from the admin dashboard — mainly to demo it working —
while it stays OFF for him most of the time. He does NOT want to authenticate
every single time he opens a build.

## Requirements

1. **2FA method: TOTP** (authenticator app, RFC 6238). Codes are time-based and
   generated on the device, so a code check needs NO network at the moment of
   entry — this is what makes 2FA compatible with the offline-pass design.
2. **Enrollment is online, once.** Corey enrolls his own authenticator (QR +
   manual key) with Vesper walking him through it. Same flow for any user he
   enables 2FA for.
3. **Admin per-user 2FA toggle (the "god mode" switch).** In the access
   dashboard, Corey can, for ANY account including his own:
   - turn the 2FA requirement ON or OFF,
   - force a reset / re-enrollment of that user's authenticator,
   - see each user's current 2FA state (off / enrolled-not-required / required).
   Primary purpose: testing and demos (e.g., showing the mayor the full flow),
   then turning it back off.
4. **Corey's own default: 2FA OFF.** It goes on only when he is testing or
   demoing. This is his explicit choice for his account; it is not a system
   default for other users.
5. **Not every time.** A successful sign-in (with 2FA when required) issues a
   persistent trusted session / device grant with a defined lifetime, so Corey
   is not re-challenged on every open. 2FA is challenged at enrollment, on a
   new device, and when the trusted grant expires.
6. **Offline behavior.** No new enrollments, no toggle changes, and no new-user
   approvals while offline. An already-approved device carries its signed,
   expiring offline pass as designed; offline opens are logged locally and
   sync when connectivity returns.
7. **Audit.** Every 2FA toggle flip, reset, enrollment, and failed code attempt
   is written to the access log (who did it, whose account, when) — the toggle
   is an admin power and its use is itself accountable, matching the gate's
   design premise.

---

# Added requirement — GOD MODE super-admin role (Corey, Dec 2, 2026, 20:32 CT)

Corey's words: "just give me god mode so that I can give access to whoever I
want to... give me god mode until it's time for me to hand it out to somebody
else and give them god mode." Added by Vesper at Corey's direction after a
direct steer to the building agent failed on routing — the building agent
should check whether the current build already covers each point below.

## Requirements

1. **One super-admin role ("god mode"), held by Corey's account.** The holder
   has unrestricted grant and revoke across ALL builds — demo, test, live,
   the OCR scanner, and the APKs — plus per-account 2FA toggles for any
   account including his own (see the 2FA requirements above). No approval
   friction: no countersigning, no second confirmation step imposed by the
   system on the holder's own grants.
2. **Transferable.** God mode can be handed to another account in one
   deliberate admin action — this is Corey's future Foundation handoff. There
   is exactly one holder at a time. A transfer is confirmed in the UI and
   written to the access log; after transfer, the previous holder holds no
   super-admin power.
3. **Still audited.** Every god-mode action — grants, revocations, 2FA flips
   and resets, and the transfer itself — is written to the access log (who,
   whose account, when). God mode removes friction, not accountability.
4. **Corey's own 2FA stays OFF by default.** Per requirement 4 above, his 2FA
   requirement is off except when he turns it on to test or demo, and a
   successful sign-in leaves a trusted device grant until the pass expires —
   god mode does not change his own sign-in experience.
5. **Demo-phase provisional.** The current access setup is for the demo phase
   and will be re-cut when SURNIA ships. Policy knobs — who may request
   access, which builds exist, 2FA defaults — stay configurable by the
   god-mode holder in the dashboard, not hard-baked into the gate.

---

# Related provision — BACKUP-ACCESS.md (Dec 2, 2026)

The backup-admin / break-glass provision lives in `BACKUP-ACCESS.md`
(same folder). Two points in it touch these requirements:

1. **The god-mode transfer (requirement 2 above) is the activation
   mechanism** for a designated backup admin — a temporary, time-boxed
   (14-day maximum) transfer with automatic reversal, not a second
   super-admin. The backup cannot transfer god mode onward, cannot
   change the holder's own 2FA state, and every action inside the
   window is audit-logged per requirement 3 above.
2. **Recovery codes are part of enrollment.** If the god-mode holder
   enables TOTP on his own account (requirement 4: off by default), the
   one-time recovery codes issued at enrollment are stored with his
   other recovery material — never only on the phone that might die.
   A lost handset must not become a lost gate.
