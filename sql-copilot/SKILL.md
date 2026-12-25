---
name: sql-copilot
description: "Answers questions about a SQLite database by reading its schema, running read-only SQL and explaining the result. Use when the user asks about data in a .db, .sqlite or .sqlite3 file, or wants an SQL query written, run or explained."
---

# SQL Co-pilot

Run the script below. Never open the database in any other way.

`SKILL_FOLDER` means the folder that holds this SKILL.md. It is NOT the user's working folder. Replace `SKILL_FOLDER` with that folder's full path in every command. Use `python3` if `python` is not found.

## Workflow

1. Find the database file the user means. If more than one could match, ask which one and stop.
2. Read the schema first. Always do this before writing SQL:
   `python "SKILL_FOLDER/scripts/sql.py" schema "DB_FILE"`
3. Write ONE `SELECT` query (or `WITH ... SELECT`) using only tables and columns shown in step 2. Put text values in single quotes.
4. Run it:
   `python "SKILL_FOLDER/scripts/sql.py" query "DB_FILE" "SELECT ..."`
5. If the output starts with `ERROR`, fix the query using the schema and run it again. Try at most 3 times, then stop and show the error.
6. Stop and report:
   - the answer in one or two plain sentences
   - the SQL you ran
   - the result table
   - any assumption you made (for example, what "best" means)

If the result says it was cut off, say so. Add `--limit 200` only if the user needs more rows.

## Rules

- Never run INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, ATTACH or PRAGMA statements. If the user asks to change data, refuse and explain that this skill is read-only.
- Never try to get around a "blocked" message.
- Never invent tables, columns, rows or numbers.
- If the question cannot be answered from the schema, say which information is missing and stop.
