---
name: Task Directive Template
about: State here the purpose of this issue template.
title: ''
labels: ''
assignees: ''

---

## Purpose
State the operational or user-driven necessity. One concise paragraph.

## Scope
Define the specific components, files, or systems affected.
- Core behaviors to implement
- Included migrations or API adjustments
Use directive verbs: “Add”, “Update”, “Enforce”, “Create”.

## Acceptance Criteria
Clear binary conditions for completion.
If it cannot be verified, it is not valid criteria.

Approved examples:
- “Unauthenticated request to GET /workouts returns 401.”
- “Authenticated user only accesses workouts where workouts.user_id = current_user.id.”
- “Migration executes on both empty and existing databases without error.”

Unacceptable examples:
- “Auth works.”
- “Security improved.”

## Exclusions
Prevents uncontrolled expansion and unnecessary architectural deviation.

Explicitly state what is not included:
- “No RBAC or administrative roles within this directive.”
- “No redesign of social login interface.”
- “No implementation of refresh token rotation hardening.”

## Verification Plan
Define how compliance with criteria will be proven.
- Required unit, integration, or end-to-end tests
- Manual verification procedures
- Edge conditions (expired session, invalid ownership, missing cookie)
- Commands to execute (pytest, specific test files, etc.)
Must be executable by any qualified contributor.
