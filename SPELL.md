# Blood Forge — the spell

**Status:** Cast

## Purpose

The spell posts one `hook_validate` request on the corrected Blood Petition chain (blood-petition at b0b6247, the BG-01-A structural repair) and reports the node's verdict. The registered table holds exactly one operation: `hook_validate`. The params are built from a template whose values are JSON-escaped data, parsed as exactly one JSON object by the structural parser in the spell, judged against the registered schema, and the envelope is built by the spell itself from the parsed tree. The `code` value also faces the local pipeline checks the spell carries from Hookcraft S2: well-formed even-length hex, at most 65,535 bytes, the wasm magic at the head.

## The law of this spell

Forge asks; it never installs. Forge never signs and never submits. No code path in this spell builds a SetHook or any other transaction: the one registered operation is a validation request, and validation changes nothing on any ledger. SetHook stands outside the registered table by design, refused as an unregistered operation before the wire.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file and template file, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Stated plainly:** the spell reads only the files named in its arguments and queries only the node the policy admits. Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_forge <policy-file> <url> <op> <template-file> [key=value ...]`. The verdict set stands in the source header of `main.blood`, and the protocol block in README.md shows a real run.

- Exit 0 on a posted response of any status.
- Exit 1 on a Gate denial, an exceeded limit, or a transport failure.
- Exit 2 on a policy, template, param, operation, or usage error, before any wire contact.

## The rendering

- The node's verdict renders verbatim in the response body after the POSTED receipt line: `valid`, the instruction counts, and the node's log lines stand as the node spoke them. The spell never tidies a refusal into a pass.
- The local pipeline checks are a fence, not a verdict: they keep malformed code off the wire. The structural checks — guard counts, worst-case instruction counts, import and export shapes — are the node's own work, and the chapter claims nothing for them beyond the node's word.

## Limits

One request per run. The response limit is the `max_bytes` argument, default 262144, capped by the compiled-in operator ceiling of 1,048,576 bytes, enforced at the wire by `pkg/http`. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- An unregistered operation earns FORGE_ERROR before the Gate judgement, before the template is read, before the wire.
- A structural params failure — an escaped prohibited key, a duplicate key at any depth, trailing content, a forbidden key, a wrong kind, a missing key — earns its named PARAM_ERROR with no wire contact.
- A code value failing the local pipeline checks earns PARAM_ERROR code=<reason> with no wire contact.
- A transport failure earns POST_ERROR. The spell never renders a partial result as if it were whole.

## Proof tier

The Blood binary's tier is the **fixture tier**: the court's Mock carries the node's recorded `hook_validate` verdict for the Pulse module (Hookcraft cookbook, log 0008), and the spell's posted run renders it whole. The **live tier stands in the cross-check**: forge.py posts the same Pulse module to the live Xahau testnet node over HTTPS and compares the verdict field for field with the recorded one (valid=true, instruction_count_hook 54835, instruction_count_cbak 0 — AGREE), and posts a truncated module and records the node's negative verdict (valid=false). The spell itself speaks no https, so no live claim is made for the binary; the chapter states the split in the open.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
