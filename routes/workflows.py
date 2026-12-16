from flask import Blueprint, flash, redirect, render_template, request, url_for

from database.db import get_db
from routes.common import number, required

bp = Blueprint("workflows", __name__, url_prefix="/workflows")

TEMPLATES = [
    ("Organizing lecture notes", "University & Academic", "When new lecture notes are saved",
     "Lecture files; course name; preferred format", "Identify course and date; extract headings; sort into course folders; flag uncertain labels",
     "Local file browser; optional OCR tool", "Organized notes and a review summary",
     "Confirm before moving or renaming files", "Keep originals; report unreadable files; never overwrite existing notes", 2, 30),
    ("Assignment deadline tracking", "University & Academic", "When an assignment notice is added",
     "Course; due date; assignment details", "Parse due date; create a task draft; check for duplicates; notify for approval",
     "Calendar or task manager (manual connection required)", "Draft deadline and checklist",
     "Required before creating or changing calendar events", "Flag ambiguous dates and retain the source notice", 2, 20),
    ("Generating revision questions", "University & Academic", "When a study topic is selected",
     "Reviewed study notes; topic; question count", "Extract key concepts; draft varied questions; check coverage; prepare answer key",
     "Local language model or manual prompt (not included)", "Question set and answer key draft",
     "Review all generated material for accuracy", "Mark unsupported answers; do not treat output as authoritative", 3, 35),
    ("Creating study summaries", "University & Academic", "When a set of notes is selected",
     "Reviewed notes; target length; course", "Extract main ideas; create outline; draft concise summary; compare against source",
     "Local document editor; optional local AI tool", "Summary draft with source references",
     "Human checks facts and citations", "Preserve original; flag missing or conflicting source material", 3, 40),
    ("Running tests after code changes", "Software Development", "When files change in a local project",
     "Project path; approved test command; changed files", "Detect project test configuration; run the configured test suite; capture result; summarize failures",
     "Python or project test runner; local shell (user-configured)", "Test result and failure summary",
     "User explicitly configures and approves commands; this plan executes nothing", "Never construct commands from generated text; preserve logs; stop on timeout", 2, 15),
    ("GitHub repository checks", "Software Development", "Before a pull request is opened",
     "Repository; branch; configured checks", "Review status checks; inspect changed file list; summarize failing checks; draft readiness note",
     "GitHub CLI or API (credentials and permissions required)", "Readiness report; no changes submitted",
     "Required before publishing comments or changing repository state", "Report access failures and stale results; do not bypass protections", 3, 20),
    ("Code quality checks", "Software Development", "On a scheduled review or before a release",
     "Repository; approved lint and type-check commands", "Run configured static checks; group findings; compare against baseline",
     "Project linter and type checker", "Prioritized quality report", "Human reviews and applies suggested fixes",
     "Do not auto-edit code; capture tool versions and exit status", 2, 25),
    ("Project documentation", "Software Development", "When project interfaces or setup change",
     "Reviewed change summary; existing docs; project conventions", "Identify affected docs; draft updates; check commands and links",
     "Repository editor; markdown checker", "Documentation change draft", "Human approves before commit",
     "Keep existing content; flag details that cannot be verified", 2, 25),
    ("Tracking job opportunities", "Digital Work", "When an opportunity link is saved",
     "URL; role; organization; source; date found", "Capture user-provided details; apply tags; add follow-up reminder draft",
     "Local spreadsheet or user-selected tracker", "Opportunity record and reminder draft",
     "User reviews details and any reminder", "Do not scrape sites or submit applications automatically", 2, 20),
    ("Monitoring application progress", "Digital Work", "When an application status is updated",
     "Application; status; last contact; follow-up date", "Update local record; identify overdue follow-up; prepare a message outline",
     "Local tracker and email client (manual review)", "Status summary and follow-up draft",
     "Human approval for all external messages", "Protect personal data; never send without approval", 2, 15),
    ("Organizing work tasks", "Digital Work", "At the start of a work session",
     "Task list; priorities; available time", "Group tasks by project; rank by user priorities; draft a focused plan",
     "Local task list", "Daily work plan draft", "User confirms priorities and schedule",
     "Do not change deadlines or silently discard tasks", 1, 15),
    ("Organizing downloaded files", "Computer Management", "When requested by the user",
     "Selected folder; destination rules; file types", "Preview proposed groups and moves; detect collisions; prepare a change list",
     "Local file manager; optional file metadata tool", "Dry-run organization plan", "User confirms each batch; no automatic deletion",
     "Keep originals until confirmed; skip collisions; report every proposed operation", 2, 20),
    ("Creating backups", "Computer Management", "At a user-chosen schedule",
     "Selected folders; backup destination; retention policy", "Check available space; copy to destination; verify checksums; report outcome",
     "Operating-system backup utility or user-selected tool", "Verified backup report", "User configures destination and retention",
     "Never overwrite the only copy; alert on verification failure; no cleanup by default", 3, 25),
    ("Cleaning temporary files safely", "Computer Management", "When manually requested",
     "User-selected temporary folder; age threshold", "List candidate files; estimate space; show dry-run results; request confirmation",
     "Operating-system file manager", "Reviewable candidate list", "Explicit user confirmation required for each cleanup",
     "Never delete personal files; exclude unknown locations; stop on permission errors", 2, 10),
]


@bp.get("/")
def index():
    db = get_db()
    workflows = db.execute("SELECT * FROM workflows ORDER BY created_at DESC").fetchall()
    return render_template("workflows.html", workflows=workflows, templates=TEMPLATES)


@bp.post("/create")
def create():
    db = get_db()
    template_index = request.form.get("template_index", "")
    if template_index:
        try:
            item = TEMPLATES[int(template_index)]
        except (ValueError, IndexError):
            flash("Choose a valid workflow template.", "error")
            return redirect(url_for("workflows.index"))
        name, _category, trigger, inputs, steps, tools, outputs, approval, errors, difficulty, savings = item
        purpose = f"A reviewable workflow plan for {name.lower()}."
        source = name
    else:
        try:
            name = required(request.form, "name", "Workflow name", 160)
            purpose = required(request.form, "purpose", "Purpose")
            trigger = required(request.form, "trigger_text", "Trigger")
            inputs = required(request.form, "inputs", "Required inputs")
            steps = required(request.form, "steps", "Processing steps")
            tools = required(request.form, "tools", "Tools required")
            outputs = required(request.form, "outputs", "Expected outputs")
            approval = required(request.form, "approval", "Human approval")
            errors = required(request.form, "error_handling", "Error handling")
            difficulty = number(request.form, "difficulty", "Difficulty", 1, 5, True)
            savings = number(request.form, "weekly_savings_minutes", "Expected weekly savings", 0, 100000)
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("workflows.index"))
        source = None
    db.execute(
        """INSERT INTO workflows (name, purpose, trigger_text, inputs, steps, tools, outputs,
        approval, error_handling, difficulty, weekly_savings_minutes, source_template)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, purpose, trigger, inputs, steps, tools, outputs, approval, errors, difficulty, savings, source),
    )
    db.commit()
    flash("Workflow plan saved. It has not been executed.", "success")
    return redirect(url_for("workflows.index"))


@bp.post("/<int:workflow_id>/delete")
def delete(workflow_id):
    db = get_db()
    db.execute("DELETE FROM workflows WHERE id=?", (workflow_id,))
    db.commit()
    flash("Workflow plan removed.", "success")
    return redirect(url_for("workflows.index"))
