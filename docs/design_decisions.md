# Design decisions
* The worked example in the report (p. 3) and slides (slide 5) determines the acceptance values. The color mockups on report p. 10 use illustrative post-transfer shares. The implementation follows their sidebar, navigation, color order and card layout.
* The final exam sheet sets a two-use-case minimum for this two-person project. All three original cases are implemented. The instructor decides extra-use-case credit.
* Opening a project on one computer implements the join-project concept. The prototype has no accounts or network collaboration. Each newly created project opens Team so the student can add an owner before the first task.
* Effort counts all tasks. Only unfinished tasks are eligible for suggestions. Deadlines break ranking ties. Skills limit eligibility. Completion is a separate count.
* Unspecified ties use ascending stable IDs. Tenths of a percent are apportioned by largest remainder. Roles are descriptive. Local identifiers and owner names are enough for a classroom demonstration.
* Adding a member is separate from saving project details. Team and project settings link the two steps. A shared create/edit form preserves the same controls for both actions.
* Confirmation applies to generated reassignments, deleting tasks and resetting the demo. The reset flag is fixed by the server. A reset rebuilds relative due dates for the next session.
* Browser writes require a JSON object and a custom same-origin header. The application exposes no cross-origin permission. Parameterized queries, template escaping and project-scoped foreign keys are used. Hosting as a shared internet service would require a separate security and access design.
* The report spells Liu's given name “Alen”; the presentation spells it “Alan.” Confirm the preferred spelling before submission. The public-facing showcase draft uses the family name temporarily.
* The diagrams, code, tests and draft implementation report in this package were produced with AI assistance. The source materials document the midterm team's work. The students should verify, edit and record their actual individual contributions in the team report.

See [source evidence](midterm_sources.md) for the original design and fit criteria.
