# FairTeam design sources

The team's midterm report and presentation document the design that preceded the working prototype. The final exam handout sets the grading criteria. Page and slide numbers below are one-based.

## Design and user research

The team described group projects in which students count assignments while dividing work. A debugging task can take an evening, and a presentation can require hours of layout and citation work. A shared list shows who owns a task, but teammates can still discover an imbalance close to the deadline. FairTeam lets students compare their estimates early and discuss a specific change.

| Midterm source | What it contributes |
| --- | --- |
| *FairTeam.pdf*, pp. 1–3 | College students as the target group, a team-assistant conceptual model, and the mathematical example. |
| *FairTeam.pdf*, pp. 3–6, and presentation slide 6 | Three student profiles in the requirement-gathering notes. Bob described unexpected debugging time and skill requirements. Bansen described slide preparation and the difficulty of asking for help. Max described changing plans and the value of team approval. |
| *FairTeam.pdf*, p. 6, and slides 7–8 | The Alex persona needs editable estimates and a workload overview. The Mia persona wants to see where she can help, assess whether her skills fit and discuss the change. The affinity diagram groups the source notes into needs, challenges and desired functions. |
| *FairTeam.pdf*, pp. 8–9, and slide 9 | The three use cases cover entering tasks, identifying a workload gap and reviewing a proposed transfer. |
| *FairTeam.pdf*, pp. 10–16, and slides 10–14 | Storyboard, flows, paper and physical models, four colored interface screens and a plan for a web prototype. The AR board was an alternative concept. |

These are notes and personas from the midterm. The five-participant final evaluation requires separate observations of people using the working system.

## Volere fit criteria

| No. | Requirement from midterm report pp. 6–8 | How the team can check it |
| --- | --- | --- |
| 1 | Save a task with a name, estimated hours greater than zero, a Low/Medium/High difficulty, a valid deadline and an owner. | Enter a task, reopen it and compare every entered value. Try invalid values and verify the form identifies the fields to correct. |
| 2 | Show each member's estimated workload, percentage and bar after the first task. The displayed shares must total 100% within 0.1 percentage points. | Open an assigned project with at least one member who has no tasks. Compare every share and the sum. |
| 3 | Warn when the difference between the greatest and smallest shares reaches 20 percentage points. | Below 20, expect “Workload is balanced.” At 20 and above, expect “Workload may be unbalanced.” |
| 4 | Offer an eligible move that reduces the gap. Name the task and both owners. | Inspect the predicted gap and skill match. In an unbalanced project with no improving eligible move, expect “No suitable reassignment found.” |
| 5 | Let the user accept or reject a suggestion. | Select “Keep Current Tasks” and verify ownership stays the same. Confirm “Apply Suggestion,” then verify only the approved task changes owner and workload updates. |

The worked example in report p. 3 and slide 5 uses 1, 1.5 and 2 as difficulty weights. With 20 total effort points, Alex, Emma, David and Mia initially hold 9, 6, 3 and 2. Moving three points from Alex to Mia produces 6, 6, 3 and 5. The gap falls from 35 to 15 percentage points. Deadlines rank urgency and skills determine eligibility. The colored screen mockups illustrate layout and use their own sample percentages.

## Original media

Each link opens the image embedded in the supplied PDF. The figures show midterm design work. The separate working-prototype screenshots on the showcase were captured from the application.

| Image | Source and content |
| --- | --- |
| [Storyboard](assets/original/storyboard.jpg) | Report p. 11, figure 4. Five paper notes trace the students' problem and their decision to move a task. |
| [Physical model](assets/original/physical-model.jpg) | Presentation slide 11, right photograph. Wooden figures, colored material and task notes represent group workload. |
| [Colored mockups](assets/original/color-mockups.jpg) | Report p. 10, figure 3. The four panels show setup, task entry, suggestions and the updated dashboard. |
| [Overall flow](assets/original/overall-flow.png) | Report p. 11, figure 5. The overview connects project setup with workload review. |
| [Project wireframe](assets/original/project-wireframe.jpg) | Report p. 12, figure 7. The project form is beside the team roster. |
| [Task wireflow](assets/original/task-wireflow.png) | Report p. 13, figure 8. The three panels connect setup, task input and the saved list. |
| [Workload wireflow](assets/original/workload-wireflow.png) | Report p. 14, figure 11. The member breakdown precedes the balance decision. |
| [Reassignment wireflow](assets/original/reassignment-wireflow.png) | Report p. 16, figure 14. Review, confirmation and updated workload are distinct stages. |

## Team credit requiring confirmation

The report names **Han Cai and Alen Liu**. The presentation names **Han Cai and Alan Liu**. Confirm Liu's preferred spelling before submission. Midterm sources credit Han Cai with the report and research materials and Liu with the slides and visual prototype. Final implementation, participant evaluation and presentation contributions must be recorded from the team's actual work.

## Final exam handout

*Final Exam Requirements (1).pdf*, pp. 1–3, asks for one team report, media and a presentation. Its 35% implementation section allocates 5% to the interface description, 5% to snapshots, 5% to the development environment, 10% to the frontend and 10% to the backend including database design. Teams of two must implement at least two use cases. The instructor determines eligibility for a 5% bonus per extra case, up to 10%. Creating a project GitHub repository carries a separate potential 5% bonus.

The 10% website component requires the description, low-fidelity and working prototypes, demo video and evaluation highlights. The final team submission also needs real-user evaluation (30%), a conclusion and future work (5%), a 2–3 minute video (10%), and a presentation (10%). The evaluation requires at least five participants and at least one task for each of the three use cases. The team must report the procedure and both quantitative and qualitative findings. The handout lists December 8 and 10 for presentations and December 15 at midnight for the report and media.
