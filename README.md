# Build Three Agent Skills

A Deep Learning course project exploring three reusable AI agent skills for data cleaning, SQLite analysis, and Bangla writing. The skills were tested locally with **LM Studio Bionic** and **Qwen3.5 9B (Q4_K_M)**.

## Project Overview

This project implements and evaluates three skills:

| Skill | Purpose | Main safeguard or guideline |
| --- | --- | --- |
| **data-cleaner** | Profile CSV/Excel datasets and produce cleaned copies | Preserve the original file; review changes against source data |
| **sql-copilot** | Inspect a SQLite schema and answer database questions | Execute read-only queries; block writes |
| **bangla-writer** | Write and translate natural Bangla | Retain technical terms in English and express deadlines accurately |

## Tools and Environment

- **Agent environment:** LM Studio Bionic
- **Model used in reported tests:** Qwen3.5 9B (Q4_K_M), locally hosted
- **Other model attempted:** Gemma 4 E2B (data-cleaner)
- **Data formats:** CSV, Excel, SQLite
- **Skill instructions:** `SKILL.md` files

## Skills and Example Prompts

### 1. data-cleaner

Profiles a CSV or Excel file, identifies data-quality issues, and saves a cleaned copy without changing the original.

**Example prompt:**

> Is the data in students_raw.csv okay? Clean it and save a new copy.

**Observed limitations:** Gemma 4 E2B selected the skill but did not execute its script. Early Qwen runs used an incorrect script directory and made inaccurate claims about removed rows. Later runs also filled missing values or altered outliers incorrectly. The skill instructions were updated to require a full script path, but outputs still need manual validation.

### 2. sql-copilot

Reads the schema of a SQLite database and executes a read-only query to answer a question. Database writes are blocked.

**Example workflow:**

1. Explicitly ask the agent to use the `sql-copilot` skill.
2. Ask it to run the skill's script in the terminal to inspect the schema of `shop.db`.
3. Ask: *Which product category earned the most money? Show the SQL you ran.*

**Observed limitations:** Without explicit script instructions, the agent answered without running `sql.py` and confused **198 order lines** with **142 orders**. An additional counting rule was added to `SKILL.md`, but this change was not retested in the report.

### 3. bangla-writer

Produces or translates natural Bangla while keeping technical terms in English where appropriate. This is an instruction-only skill.

**Example prompt:**

> Use the bangla-writer skill. First read its SKILL.md file and follow it. Translate into Bangla: Please upload your zip file to the course portal by 25 December.

**Observed limitations:** An initial attempt selected the skill without successfully opening its instructions and mistranslated the deadline. Explicitly providing the `SKILL.md` path and adding a deadline rule improved the process, but the retest still contained a Bangla wording error.

## Lessons Learned

- **Skill selection does not guarantee execution.** Ask the agent to read the skill instructions and run the relevant script when required.
- **Use explicit paths.** Full paths to `SKILL.md` and scripts can prevent incorrect file resolution.
- **Validate results independently.** Small models may invent data-cleaning changes, confuse database counts, or produce translation errors.
- **Keep read-only boundaries.** Database inspection and analytics should not modify the underlying database.
- **Retest after changing instructions.** Some reported fixes were not fully validated.

## Repository Setup

This README summarizes the accompanying assignment report. Exact repository layout, installation commands, script arguments, and dependencies are **not specified in the report**; refer to the actual skill folders and scripts before running them. In particular, use the full paths applicable to your own environment rather than copying machine-specific paths from screenshots.

## Academic Information

- **Course:** CSE638 - Deep Learning
- **Program:** M.Sc. in Computer Science and Engineering (Major in Data Science)
- **Team:** DL Dynamics
- **Authors:** Sayone Dey (262-25-005) and Md. Saimim Islam Khan Hamim (262-25-032)
- **Submitted to:** Sadat Hossain, Adjunct Faculty, Daffodil International University



