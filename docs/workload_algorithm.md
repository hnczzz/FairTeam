# Workload calculation
Multiply estimated hours by 1 for Low difficulty, 1.5 for Medium and 2 for High. Add the effort points for each member. Divide each member total by the team total and multiply by 100. Include members with zero tasks and keep completed work in the calculation. Progress is the separate count of completed tasks divided by all tasks.

The gap is the largest member share minus the smallest, in percentage points. A gap ≥20 displays **Workload may be unbalanced.** Below 20 displays **Workload is balanced.** With no tasks the interface says “No workload data yet. Add tasks to calculate team workload.” With one member and tasks it asks for another member to enable comparison.

The engine reconstructs exact fractions from the decimal representation of stored hours. It compares the unrounded gap. To display shares it distributes 1,000 tenths of a percent. First give each member their whole tenths, then assign remaining tenths to the largest remainders, breaking ties by member ID. Displayed shares of a nonempty project sum to 100%. For example three equal contributors receive 33.4%, 33.3% and 33.3%. Days until a deadline and skill names do not change effort.

| Demo member | Original tasks and effort | Before | After approved transfer |
|---|---|---:|---:|
| Alex | Build Algorithm (3 × 2), Debug and Test (2 × 1.5) | 9 pts / 45% | 6 pts / 30% |
| Emma | Write Introduction (4 × 1.5) | 6 pts / 30% | 6 pts / 30% |
| David | Analyze Dataset (2 × 1.5) | 3 pts / 15% | 3 pts / 15% |
| Mia | Design Figures (2 × 1) | 2 pts / 10% | 5 pts / 25% |

The team has 13 estimated hours, 20 effort points and one completed task in both states. The gap changes from 45−10 = 35 to 30−15 = 15 points. [Flowchart](diagrams/workload_flow.svg) · [Source](../services/workload.py) · [Boundary tests](../tests/test_rules.py).
