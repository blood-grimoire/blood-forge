<p align="center"><img src="assets/logo.png" alt="Blood Forge" width="280"></p>

# Blood Forge

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` reads and `Stdio`, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing (Batch D). This chapter speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

Request Hook validation from an authorized node and report the verdict. **The spell asks; it never installs.** Forge registers exactly one operation, `hook_validate`, on the corrected Petition chain: a structural JSON parser (exactly one object, escapes decoded before keys are judged, duplicate keys refused at every depth, trailing content refused), an envelope built from the parsed tree and serialized once, and the method from the registered spec. The `code` value also faces the local pipeline checks from Hookcraft S2 — hex form, the 65,535-byte cap, the wasm magic — before the wire. **The spell never signs. The spell never submits.** No code path in this spell builds a SetHook.

## Protocol

```
$ blood_forge fixtures/policy-lab.txt http://127.0.0.1:8924/ hook_validate fixtures/template-hook-validate.json code=<the Pulse module, 3,955 bytes, in hex>
POSTED status=200 bytes=192 fnv1a64=16877097676494377677 url=http://127.0.0.1:8924/
{"result": {"instruction_count_cbak": "0", "instruction_count_hook": "54835", "log": ["HookSet(50)[]: GuardCheck Total worse-case execution count: 54835"], "status": "success", "valid": true}}
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The Blood binary's tier is the **fixture tier**: the Mock carries the node's recorded verdict for the Pulse module. The **live tier stands in the cross-check**: forge.py posts the same module to the live Xahau testnet node over HTTPS and the verdict agrees field for field with the recorded one; a truncated module earns the node's valid=false. The spell speaks no https (pkg/tls is unaudited), and the chapter claims no live run for the binary.

## Caller

`forge.py` is the independent cross-check. It ports the spell's work to Python and runs the Blood binary against the lab double, against denying and proxy routes, and reads the live Xahau testnet itself where the chapter claims a live tier.

- `python3 forge.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **18 of 18**
- Binary: `blood_forge`, 1,801,984 bytes, native ELF
- Lab run: Blood Mock served the recorded `hook_validate` verdict for the Pulse module (Hookcraft cookbook, log 0008) and the spell posted the module and rendered the verdict whole
- L2 battery: **12 refusals** on Forge's own chain (3 unregistered operations, an escaped prohibited key, a duplicate key at depth, trailing content, an envelope member, a missing code, a wrong-kind code, a non-hex code, a bad-magic code, an over-ceiling limit) — **zero reached the Mock**, counted by the tallying proxy
- Live run (cross-check, HTTPS): the node's verdict on the Pulse module agrees with the recorded verdict field for field; a truncated module earns valid=false
- Cross-check: `forge.py check` — **AGREE** on all 23 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
