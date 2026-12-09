# AI log

One short entry per lab — a few honest lines are enough.
If you did not use AI in a lab, write one line instead: "Lab 2 — AI not used."
Never give an AI tool passwords, keys or other people's personal data.

## Lab 1 — 2026-12-09

| | |
|---|---|
| **Tool** | Gemini |
| **What I asked** | After committing my initial draft of the system description and requirements, I shared `docs/1-requirements/use-case-diagram.puml` and asked to review the PlantUML syntax, actor placement (primary vs. supporting), and naming conventions (verb + noun). |
| **What I accepted** | Accepted the suggestion to place the `Payment Service` actor with the `<<system>>` stereotype on the right side of the system boundary and verified the updated diagram by rendering the SVG on the PlantUML server. |
| **What I rejected, and why** | Rejected the suggestion to add `<<include>>` relationships for payment processing inside `Book Ticket`, because keeping the diagram simple without unnecessary `<<include>>` arrows avoids clutter and follows the lab guidelines. |

<!-- Copy the block above for Lab 2, Lab 3, Lab 4 and Lab 5. -->
