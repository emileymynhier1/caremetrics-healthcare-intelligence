# Systems analysis and implementation

This is a worked systems-analysis package for the actual CareMetrics application. Stakeholder roles and workflows are simulated design assumptions. No hospital personnel participated in requirements approval or user acceptance testing.

## Business requirements

**Problem.** Public hospital reporting spans files with different periods, units, suppression rules and populations. Copying an isolated score into a presentation can hide the distinction between a published reference and an independently calculated cohort mean.

**Objective.** Let a reviewer select an aggregate result, establish its comparison context, trace it to a source and document the next investigation. Success means the displayed value reconciles, the denominator and missingness are visible, and an unsupported conclusion is prevented. Clinical outcome improvement, operational adoption and revenue are outside the success criteria.

**Scope.** California static exploration; nationwide local analysis; source-level governance; proposed QI workflow; report exports; isolated synthetic operations and interoperability. Excluded: patient care decisions, real patient ingestion, EHR integration, identity management service, automated clinical alerts and live CMS refresh in a viewer's browser.

**Priority.** Data integrity and public read-only boundaries are release blocking. Workflow clarity, reproducible reporting and failure recovery follow. New features are deferred if they weaken evidence or create unsupported clinical claims.

## Simulated stakeholder analysis

| Role | Decision / information need | Design responsibility | Validation approach |
|---|---|---|---|
| Quality analyst | Which gap warrants investigation? | Exact period, units, peer selection, source inspection | Independently reproduce one result |
| Quality committee member | What can this finding support? | Brief finding plus limitations and next evidence | Explain a gap without asserting causation |
| Clinical improvement lead | What small process test is proposed? | Baseline, hypothesis, target, actions, PDSA | Separate proposed action from observed outcome |
| Data steward | Why was a row excluded? | Original payload, rule and review disposition | Verify source values remain immutable |
| Application administrator | Who can mutate local workflow data? | Role checks, schedule register, audit inspection | Exercise permitted and denied requests |
| Integration analyst | Where did a message fail? | Mapping, transaction, replay and exceptions | Trace a synthetic identifier across resources |
| Maintainer | Can the release be rebuilt safely? | Source contracts, locks, CI and rollback | Rebuild and compare checksums / counts |

These roles are requirement lenses, not claims of real participation, organizational approval or operational ownership.

## Current and proposed workflow

The current-state scenario is a hypothetical manual review: download several CMS files → locate a facility by name → copy scores into a spreadsheet → manually compare periods → make a slide → investigate later. Possible failure points include name mismatches, zero-filled missing values and mixed reporting windows. This is a design scenario, not an observation of a named hospital.

```mermaid
flowchart LR
 A[Select CCN and measure] --> B[Confirm period and coverage]
 B --> C[Compare official reference and selected cohort]
 C --> D[Inspect definition, adjustment and source row]
 D --> E{Evidence sufficient?}
 E -->|No| F[Document missing evidence or exception]
 E -->|For investigation| G[Draft hypothesis and proposed PDSA]
 F --> G
 G --> H[Export finding with source and limitations]
```

Public drafts are transient; local drafts persist in the workflow database. Disposition changes document review and never admit quarantined facts automatically.

## Requirements, user stories and acceptance criteria

| ID / priority | Requirement and user story | Observable acceptance criteria |
|---|---|---|
| FR01 / must | As an analyst, select a hospital using its CCN | Public selector contains 336 analyzed facilities; changing to 050335 changes HF result to 19.6% |
| FR02 / must | Compare the same measure and period | Rideout HF 22.0%, CMS US 21.3%, CA calculated mean 21.4102564 with numeric n=273; no state official rate invented |
| FR03 / must | Preserve absence and true zero | Missing period shows an empty state; HAI_1_SIR=0 remains numeric |
| FR04 / must | Trace a displayed observation | Inspector exposes source URL, SHA-256, CSV row, raw fields and preserved footnotes |
| FR05 / must | Explain measure semantics | HCAHPS adjustment, ERR versus rate, SIR meaning and specification uncertainty are visible |
| FR06 / should | Refine descriptive peers | Selected-hospital exclusion reduces HF n to 272; a disputed attribute is excluded only when used for filtering |
| FR07 / must | Investigate an exception without changing evidence | Original rejected row remains available; local review updates status and note, not raw payload |
| FR08 / should | Prepare an improvement proposal | Numeric baseline and favorable finite target required locally; public draft is labeled proposed and disappears on reload |
| FR09 / must | Export analytical context | Public report links return valid artifacts; CSV includes identity and lineage; local PDF/CSV/XLSX download works |
| FR10 / should | Follow or skip a guided workflow | All nine steps are directly accessible and lead to their relevant view |
| FR11 / should | Inspect a synthetic interface run | Valid message stores one linked observation; invalid unit/date and conflicting replay reject without corrupting accepted rows |
| FR12 / should | Investigate operational flow | Synthetic scenario has 4,303 accepted / 29 rejected rows and explicit arrival, wait and boarding denominators |
| NFR01 / must | Read-only public architecture | No /api requests or write requests during public workflow; no private database or credentials in static output |
| NFR02 / must | Deterministic, traceable ingestion | All 21 source hashes and required headers checked before loading; repeat ingestion preserves counts |
| NFR03 / must | Fail safely | Corrupt public snapshot blocks analysis with retry; unauthorized local writes fail; malformed token configuration fails closed |
| NFR04 / should | Accessible and responsive navigation | Keyboard opens/closes source dialog; visible labels; tested 390px viewport has no document overflow |
| NFR05 / must | Reproducible release | Dependency locks, meaningful test evidence, SQL reconciliation and documented runtime constraints |

No response-time or accessibility-certification target is claimed without a corresponding measured audit. Chart alternatives and data tables support review; a full assistive-technology audit remains future work.

## Traceability and acceptance testing

See [UAT and execution evidence](uat.md), [change and rollback plan](change-plan.md), [training guide](training.md) and [capabilities matrix](../../CAPABILITIES.md). Requirements are baselined to 2.0; any change to measure semantics, cohort membership or public data scope requires a source review and updated acceptance evidence.
