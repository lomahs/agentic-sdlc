# Yabane Tool

## Problem Statement

Project teams need a visual master plan (called a "Yabane") that displays tasks, their phases, and assigned personnel on a Gantt-chart-style timeline. Currently this is managed manually in Excel, making it tedious to create, update, and keep consistent. An Excel Office Add-in is needed that automates drawing and redrawing Gantt shapes on an existing user-created sheet, allowing teams to maintain an accurate project plan with clear phase sequencing, sub-phase workflow, and role assignments without hand-drawing every shape.

## Acceptance Criteria

- [ ] The add-in installs as an Excel Office Add-in and surfaces controls via a task pane or ribbon button.
- [ ] The add-in operates on an existing user-created sheet and does not modify cell data or sheet structure — it only draws and redraws Gantt shapes on top of the sheet.
- [ ] A "Draw / Redraw Plan" button triggers shape generation; no shapes are drawn automatically on file open or cell edit.
- [ ] Each task supports exactly four phases: Design, Coding, Create Test Case, and Execute (Testing).
- [ ] Each phase supports the following sub-phase workflow in order: BA Create, BAL Review, BA Fix Comment, JM Review, BA Fix Comment.
- [ ] Each task allows assigning multiple BA (doer) roles and multiple BAL (reviewer) roles, plus one JM (Japanese Manager / client approver).
- [ ] Each phase and sub-phase is represented by a date-range shape showing its start date and end date on the timeline.
- [ ] Sub-phases are enforced sequentially: BA Create must complete before BAL Review starts, and so on through the workflow chain.
- [ ] Phase dependency — Design: Coding cannot start until Design is complete.
- [ ] Phase dependency — Test Case gate: Execute (Testing) cannot start until both Coding and Create Test Case are complete (merge gate).
- [ ] Phase dependency — Create Test Case: Execute (Testing) cannot start until Create Test Case is complete (already covered by the merge gate above, enforced explicitly).
- [ ] When the user clicks Draw, shapes for all tasks, phases, and sub-phases are rendered according to the date ranges and dependency rules derived from the sheet data.
- [ ] When the user clicks Redraw, all previously drawn Gantt shapes are removed and redrawn from the current sheet data, leaving no stale shapes.
- [ ] The add-in correctly handles the case where a task has multiple BA or BAL assignees by representing each assignee's date-range contribution distinctly.

## Assumptions

- [RESEARCH] Excel Office Add-ins use the Office JavaScript API (Office.js) and run in a task pane or ribbon context, which supports drawing shapes on a worksheet via the Excel JS API's Shape collection. — source: https://learn.microsoft.com/en-us/office/dev/add-ins/excel/excel-add-ins-shapes
- [RESEARCH] Shape insertion and manipulation (add, delete, position by cell coordinates) is supported in Excel JS API for Office Add-ins, making draw/redraw feasible without COM automation. — source: https://learn.microsoft.com/en-us/javascript/api/excel/excel.shapecollection
