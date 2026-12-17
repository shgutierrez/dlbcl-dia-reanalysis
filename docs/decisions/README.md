# Analytical decision log

This folder is the project's pre-registration. Every decision that can change the result
(which matrix to use, how to impute, which survival model, which batch correction, which
significance threshold) is recorded here **before** we look at the outcome, in a numbered,
dated file. The commit that creates the file is the evidence of when the decision was made.

Why this matters: a "did not replicate" result is only as publishable as a "replicated" one
if the analysis plan was fixed in advance. See the risks section in
[`../project-plan.md`](../project-plan.md).

## How to record a decision

Copy the template below to `NNNN-short-title.md` (e.g. `0001-published-matrix-vs-reprocessing.md`).

```markdown
# NNNN — Decision title

- **Date:** YYYY-MM-DD
- **Phase:** 0 / 1 / 2 / 3
- **Status:** proposed | accepted | superseded by NNNN

## Context
What needs to be decided and why.

## Options considered
1. ...
2. ...

## Decision
What was chosen.

## Rationale
Statistical/biological argument, with references where available.

## Planned sensitivity analysis
How we will test whether the result depends on this choice.
```

An accepted decision is never edited: if you change your mind, create a new one that supersedes it.
