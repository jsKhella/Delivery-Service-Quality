# How I use AI in this project, and why you can trust the numbers

**In short**

- I made this analysis with **CURIOSITY**, an AI research system I designed. It runs on Claude, an AI made by Anthropic.
- **The AI did:** finding the data, writing the code (Python and SQL) and drafting the text.
- **I did:** I chose the questions and fixed what every number means before any data was seen. I approved every analytical decision and every change of plan, and I read and checked the code. I write SQL and Python myself.
- **AI is not trusted on its own word.** Automatic scripts with no AI in them decide whether each piece of work passes. Every number in the report can be traced back to the code that produced it, and anyone can recompute every number with one command.
- The rest of this page explains how. The evidence for this project is in [VERIFICATION.md](VERIFICATION.md), and my decisions are in [DECISIONS.md](DECISIONS.md).

---

## Why I built it this way

AI can write good analysis code quickly, but it can also make mistakes that look convincing: a wrong join, a misread column, or a number typed into the text that no code ever produced. I designed CURIOSITY on one principle: **the AI does the work, and something that cannot be persuaded checks it.**

## Who does what

| Task | Done by |
|---|---|
| Questions, definitions, standard for an answer | Me, written down and approved before any data is touched |
| Planning the steps and the checks each must pass | AI planner (Claude Opus), then approved by me |
| Finding and assessing data sources | AI scout (Claude Opus); weak sources need my sign-off |
| Writing and running the code, one step at a time | AI executor (Claude Sonnet; Opus for hard steps) |
| Redoing the key steps blind, by a different method | A second AI worker (Claude Sonnet) that cannot see the first one's work |
| Reviewing every step | A separate AI reviewer (Claude Opus) that can read but not change anything |
| Pass or fail | Scripts, with no AI involved |
| Any change of question, method or source | Only me, by typing an approval code |

Each AI worker has narrow permissions. For example, the workers that write code have no internet access and cannot delete files. Every action is recorded in a tamper-evident log.

## The checks, in brief

1. **Rules before data.** The definitions, and the checks each step must pass, are fixed before the data is opened. The analysis cannot quietly move the goalposts.
2. **Sealed data.** Every source file is fingerprinted (SHA-256) when it is downloaded, and every step re-checks it.
3. **Repeatable code.** Each step is re-run from scratch and must give byte-identical results.
4. **No typed numbers.** Numbers are recorded by the code itself, and the text may only quote numbers declared in advance. Each number in the report carries a reference to the workbook row that holds its value, source and code.
5. **Blind redo.** The steps that decide the answer are recomputed independently by a different method, and the two results must agree within a set tolerance.
6. **Independent review** of every step before it can pass.
7. **Polished versions are checked too.** The PDF, web page and Excel dashboard are filled from sealed results, then re-read and compared number by number with the report.
8. **Full record.** Every error, retry, workaround and deviation is listed in the report's Run record, problems first.

## You can check it yourself

The [REPRODUCIBILITY](REPRODUCIBILITY/) folder has the final code of every step in the order it ran, plus the exact software versions. `get_data.py` fetches the public sources, and `reproduce.py` re-runs everything from scratch and compares every number. It ends with **REPRODUCED**, or it lists exactly what differs.

## How the system keeps improving

CURIOSITY has gone through 16 versions so far. It has 363 automatic self-tests that must all pass before any new version is released. After each real run (seven so far), a separate "R&D workshop" of AI agents studies every problem in the run's log and proposes fixes, each with a test proving the bug before and the fix after. No fix goes in without my approval.

## What this does not guarantee

- The checks prove that the numbers are **consistent, traceable and repeatable**. They do not prove that the method was the best one for the question, or that the source data is itself correct. You can judge those from DECISIONS.md and the data notes.
- The reviewer and the blind redo are AI workers. They catch many errors but are not infallible, and the blind redo covers only the deciding steps.
- Numbers written as words ("a third", "doubled") cannot be checked automatically, so they are flagged for me to check by hand.
- Wording and emphasis are editorial choices.
- If a publisher changes a source file, `reproduce.py` will report it, but it cannot fetch the old version.

The AI conversations behind this project are kept private.
