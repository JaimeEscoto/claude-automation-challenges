# Claude Automation Challenges

![Claude Automation Challenges: 10 hands-on projects with step-by-step PDF guides](assets/cover.png)

Ten hands-on challenges for learning to automate real everyday and office tasks with [Claude Code](https://claude.com/claude-code).

Each challenge folder contains a PDF guide that walks you through the same three-step method:

1. **Understand the functionality**: what the tool does, its features, an example and the prerequisites.
2. **Plan with Claude**: a ready-to-paste prompt that makes Claude write a `PLAN.md` that splits the project into small, testable tasks.
3. **Execute task by task**: one prompt per task, each with a "Done when" checklist, then a final acceptance checklist, a review prompt and stretch challenges.

## The challenges

| # | Challenge | What you automate | Level | Time |
|---|-----------|-------------------|-------|------|
| 1 | [File Sorter](file-sorter/file-sorter-challenge-guide.pdf) | Sort a messy folder by file type, rename files consistently, detect duplicates, with dry run and undo | Beginner | 2-3 h |
| 2 | [Photo Batch Processor](photo-batch-processor/photo-batch-processor-challenge-guide.pdf) | Resize, convert and rename photos by date taken, strip GPS data, build an HTML gallery | Beginner - Intermediate | 3-4 h |
| 3 | [PDF Toolkit](pdf-toolkit/pdf-toolkit-challenge-guide.pdf) | Merge, split, rotate, number, watermark and compress PDFs, and turn images into PDFs, in batch | Beginner | 2-3 h |
| 4 | [Backup Automator](backup-automator/backup-automator-challenge-guide.pdf) | Incremental, verifiable backups with a retention policy and one-command restore | Intermediate | 3-4 h |
| 5 | [Notes to Website](notes-to-website/notes-to-website-challenge-guide.pdf) | Turn Markdown notes into a static website with navigation, tags, search and live reload | Intermediate | 4-5 h |
| 6 | [Invoice Generator](invoice-generator/invoice-generator-challenge-guide.pdf) | Branded, numbered PDF invoices from an Excel workbook, plus an invoice register | Beginner - Intermediate | 3-4 h |
| 7 | [Document Mail Merge](document-mail-merge/document-mail-merge-challenge-guide.pdf) | Personalized Word/PDF letters, contracts and certificates from a template and a spreadsheet | Beginner | 2-3 h |
| 8 | [Timesheet Processor](timesheet-processor/timesheet-processor-challenge-guide.pdf) | Consolidate team timesheets, apply overtime rules, flag errors, produce payroll summaries | Intermediate | 3-4 h |
| 9 | [Deadline Reminder](deadline-reminder/deadline-reminder-challenge-guide.pdf) | Daily reminder digests and calendar events for contracts, licenses and filings tracked in a spreadsheet | Beginner - Intermediate | 2-3 h |
| 10 | [Expense Report Automator](expense-report-automator/expense-report-automator-challenge-guide.pdf) | Receipts (PDFs and photos) to a reviewed expense report, using the Claude API to read them | Intermediate - Advanced | 4-5 h |

Challenges 1-5 are general productivity tools. Challenges 6-10 focus on office work.

## How to use a guide

1. Create an empty folder for the challenge and open it in Claude Code (desktop app, CLI or IDE extension).
2. Run `git init` so you can commit after each task.
3. Paste the **planning prompt** from the PDF and review the `PLAN.md` that Claude writes.
4. Paste the **execution prompts** one at a time. Check the "Done when" list and commit after each task.
5. Finish with the acceptance checklist and the review prompt.

Every challenge starts by generating its own fake sample data, so you never need to practise on real files or personal information.

## Editing or adding challenges

All guide text lives in [`tools/guides.json`](tools/guides.json). To regenerate the PDFs after editing it:

```bash
pip install reportlab
python tools/build_guides.py
```

The cover image is generated with `python tools/build_cover.py` (requires Pillow and the macOS system fonts) and lists the challenges from the same JSON file.

To add a challenge, add a new object to the `projects` array with the same fields as the existing ones. Challenges are numbered in the order they appear in the file.
