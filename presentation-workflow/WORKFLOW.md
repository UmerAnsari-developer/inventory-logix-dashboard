# Team workflow and hand-off contract

## Agent order

| Stage | Agent | Input | Required output | Approval gate |
|---|---|---|---|---|
| 1 | Project Analyst | Repository and docs | Analysis pack, feature matrix | Project facts classified |
| 2 | Strategic Planner | Approved analysis | Storyline and slide plan | Coverage and sequence approved |
| 3 | Design Architect | Analysis + slide plan | Design system and layout spec | Visual system approved |
| 4 | Research & Evidence | Analysis + plan | References, screenshots, observed results | Evidence traceable to project |
| 5 | Presentation Developer | All approved packs | Runnable HTML/CSS/JS | Build opens and controls work |
| 6 | QA & Validation | Project + build + evidence | QA report and PASS/FAIL | Critical/major defects resolved |

## Parallel work

Agent 03 and Agent 04 may work in parallel after Agent 01 is approved. Agent 05 must wait for the plan and design specification, and must use the evidence pack where screenshots or actual outputs are required.

## Evidence status labels

- VERIFIED: directly observed in code, database, tests, docs, or running application.
- PARTIALLY VERIFIED: only part of the claim was confirmed.
- UNVERIFIED: evidence unavailable.
- PLANNED: described as future work, not implemented.

## Default slide guidance

Adapt the count and content to the project; do not force every slide into every presentation.

Typical sections:
1. Title
2. Executive overview
3. Problem / motivation
4. Existing approach and limitations
5. Proposed solution
6. Objectives and scope
7. Technology stack
8. Architecture
9. Data model / ERD (if relevant)
10. Functional modules
11. Workflow
12. Live application screenshots
13. Implementation highlights
14. Testing and validation
15. Results and evaluation
16. Limitations and future scope
17. Conclusion / Q&A

## Required QA checks

- Every factual claim has a traceable source or is marked as unverified.
- Every screenshot is from the real project or clearly labelled as a wireframe/mock-up.
- Every metric is traceable to a query, report, test output, or source dataset.
- Architecture and ERD match the actual implementation.
- Planned features are not presented as implemented.
- No secrets, credentials, or sensitive user/customer data are exposed.
- Keyboard navigation, fullscreen, progress, and slide controls work if included.
- Images, fonts, scripts, and styles load without console errors.
- Slides remain readable at presentation resolution and a smaller viewport.
