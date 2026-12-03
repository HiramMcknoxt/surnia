<!-- VESPER · the evening watch -->
# SURNIA tester consent — the canonical acknowledgment

*One text, everywhere. This is the single canonical wording every SURNIA
tester agrees to — in the access-request form's acknowledgment checkbox, in
`FEEDBACK.md`, on the friends-testing Space, and beside the APK downloads on
the gated front door. If the wording ever changes, it changes here first and
the copies follow. Set Dec 2, 2026.*

## The acknowledgment

> **I understand and agree:**
>
> 1. **Personal and non-transferable.** Access is granted to me alone. I
>    will not share my sign-in, my access, or any build I am given, and I
>    will not let anyone else use my access.
> 2. **Tied to my identity.** My activity in the system is attributable to
>    me, and misuse of the system is my responsibility.
> 3. **Test plates only.** I will test only with license plates I own or am
>    authorized to use — my own vehicles or test plates. I will not use
>    plates belonging to other people, and I will never share hotlist data.
> 4. **Shared data improves the system — nothing more.** Anything I send
>    back — feedback, misread reports, and plate stills sent to
>    feedback@autviam.net — goes to a private workspace, is used only to
>    evaluate and improve SURNIA, and is never published as-is.

## Where it appears

| Surface | Form it takes |
|---|---|
| Access-request form | The required acknowledgment checkbox (single-option text carrying all four points), with the testing-consent summary in the form description |
| `FEEDBACK.md` (repo root) | The four points, as the consent block above the feedback channels |
| Friends-testing Space | A "The agreement" section quoting the four points |
| Gated front door (`/portal/`) | The four points beside the APK downloads, with the offline-APK disclaimer (below) |
| Access dashboard | Not displayed — the dashboard records *that* the acknowledgment was given (every form request carries it); the text lives here |

## The offline-APK disclaimer (front-door download text)

The Android apps cannot enforce any of this themselves — they are offline
by design, with no sign-in inside them. The front door therefore carries
this beside every APK download, in plain sight:

> The Android apps run offline by design: no INTERNET permission, no
> sign-in inside the app, nothing that can check who is holding the phone.
> The sign-in gate on this page is the control — once an APK is
> downloaded, it cannot enforce a sign-in. By downloading, you agree to
> the acknowledgment above: the app is yours alone, you will not share the
> file or install it for anyone else, you will test only with plates you
> own or are authorized to use, and misuse of the app is your
> responsibility. If you are not willing to hold it on those terms, don't
> download it.

The dashboard's per-build APK switches remain the distribution record —
who was handed which build, when, and by whom — and a front-door download
is recorded against the signed-in identity the same way.
