# Open NET SR Linux Adapter

**Language:** [Deutsch](README.de.md)

## What is Open NET SR Linux Adapter?

The Open NET SR Linux Adapter is intended to become an independently
publishable library for provisioning approved communication rules on Nokia SR
Linux via the gNMI interface using candidate configuration and JSON-IETF
encoding. Open NET defines the desired state, approvals, adoption, and
verification; the adapter is intended to implement the product-independent
target contract of the Open NET framework without its own runtime or database
and without changes to the core. It manages permissive ACL and traffic-filter
rules and their application points in a bound network instance and on approved
interfaces; routing, NAT, load balancing, and general device administration are
outside its scope.

## What can I do today?

Rules for this section: honest current state — what **now** works, not what
is planned. No success claim without executable evidence.

Current status: The requirements specification is available as a draft;
adapter code, completed technical and architecture views, and ADRs are not
yet available. The following harness commands are available:

- `make help` lists the available Make targets.
- `make baseline-verify` checks the vendored baseline `v7.2.0` offline for
  integrity and completeness.
- `make environment-check` checks the declared host tools against
  `tools/harness/environment-inventory.txt`.
- `make docs-check-host` checks documentation references once `d-check` has
  been provided via `make dcheck-fetch`.

## Note for operators: save changes permanently

By factory default, SR Linux does not save changes permanently. After a restart,
the last saved configuration applies again: access that was withdrawn is open
again, even though the withdrawal had taken effect before. Therefore enable
`auto-save` on the device. This applies to withdrawals by hand as well as by a tool.

1. **Compare:** `diff startup` shows what is running but not saved. Run it with an
   account that may read everything; whatever it may not read is missing without
   notice.
2. **Clarify:** Decide what should remain, including withdrawals already considered
   done. The next step saves everything that is running.
3. **Save and enable,** in a private candidate:

   ```text
   enter candidate private
   set / system configuration auto-save true
   diff
   ```

   If `diff` shows only `auto-save`, continue with `commit save`. If it shows more,
   abort with `discard now` and first find out where it comes from. If it shows
   nothing, `auto-save` is already enabled. Without `private`, the commit can
   activate uncommitted changes made by others.
4. **Check:** Afterwards, `diff startup` no longer shows anything. If it still does,
   clarify it and save with `tools system configuration save`.

From then on, every commit saves the entire running configuration. If saving fails,
the device rejects the commit. This was measured on SR Linux 26.7.2 in a container,
not on hardware and not with a power failure; see the
[measurement report (German)](docs/messungen/2026-12-25-srlinux-neustart.md) for details.

## Why Open NET SR Linux Adapter?

Open NET defines approved communication rules; SR Linux implements them as ACL
and traffic-filter rules on interfaces, subinterfaces, and network instances.
This adapter is intended to manage exactly these application points through the
candidate configuration and commit mechanism without creating interfaces or
network instances itself. Foreign additive rules are detected and reported; no
isolation guarantee is made without proven enforcement.

## Core principle

Open NET remains authoritative for desired state, approvals, and verification;
the adapter implements only the approved target specification. Managed rules
are intended to be identified through a fixed ownership field and are addressed
by their configuration path within the administrative scope; matching names or
match expressions alone never result in the takeover of foreign rules.

## What makes it trustworthy?

- **Process:** [`AGENTS.md`](AGENTS.md) (hard rules), [`harness/README.md`](harness/README.md) (source precedence, gates).
- **Contracts:** [`spec/lastenheft.md`](spec/lastenheft.md) (`LH-*` IDs with acceptance criteria); the technical and architectural views are in [`spec/specification.md`](spec/specification.md) and [`spec/architecture.md`](spec/architecture.md).
- **Gates:** `make baseline-verify` (baseline integrity), `make environment-check` (host tools), `make docs-check-host` (documentation references), and `make gates` (full run); `make help` shows the targets and their prerequisites.
- **Auditability:** Decisions in `docs/plan/adr/`, planning in `docs/plan/planning/`.
