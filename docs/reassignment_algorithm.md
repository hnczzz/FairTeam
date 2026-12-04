# Reassignment rules
The search runs on the current project only. Each eligible transfer moves one unfinished task from a member with more effort to a member with less. Normalize skills using case folding, trimmed whitespace and comma separation. The recipient must have every required skill. A missing requirement list admits any otherwise eligible recipient. An empty member skill list cannot satisfy a nonempty task requirement.

1. Compute the current gap. With fewer than two members or a gap below 20, return no move.
2. For each unfinished task with an owner in this project, check potential recipients. Copy the effort totals, subtract the task's effort from the current owner and add it to the recipient.
3. Keep only transfers that strictly reduce the exact gap. Rank by smallest new gap, then earliest deadline, then smallest task ID and smallest new owner ID.
4. Return the best candidate, its owner names, skill requirement, old and predicted member shares, change in gap and project revision. Preview does not write anything.
5. **Keep Current Tasks** dismisses the preview locally. **Apply Suggestion** opens the dialog. After confirmation the server takes a write lock, recomputes the best move, checks its revision and IDs, and commits one owner change and one history entry together.

A balanced team needs no transfer. An unbalanced team with no improving candidate sees “No suitable reassignment found.” The algorithm evaluates one move at a time, so a swap or a sequence of moves may improve a project even if the system finds none. Its recommendations depend on estimates and declared skills. It is a deterministic rule-based system.

[Flowchart](diagrams/reassignment_flow.svg) · [Implementation](../services/reassignment.py) · [Atomic approval tests](../tests/test_api.py).
