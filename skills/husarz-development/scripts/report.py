"""Build a standalone, live-updating local task report from its Markdown records."""

import argparse
from base64 import b64encode
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
from html import escape
from pathlib import Path
import json
import os
import re
import sys
import tempfile
import time
import webbrowser

ASSETS = Path(__file__).resolve().parents[1] / "assets" / "report"
PAGE_NAME = "report.html"
REVISION_NAME = "report-version.js"
STATES = ("pending", "active", "waiting", "blocked", "done", "skipped")
EVENTS = ("decision", "change", "accepted-risk")
REVIEW_PRIORITIES = ("high", "mid", "low")
REVIEWERS = {"kopernik": "Kopernik", "malysz": "Małysz"}
PLAN_FILENAME = re.compile(r"plan-v([1-9][0-9]*)\.md")
PLAN_TITLE = re.compile(r"# Plan v([1-9][0-9]*)")
PLAN_STATUS = re.compile(r"<!-- plan-status: (draft|pending|approved) -->")
LEGACY_PLAN_REVISION = re.compile(r"Revision ([1-9][0-9]*)\s*[—–-]\s*(draft|pending|approved)(?: in chat)?")
PUBLICATION_TIME = '<time class="updated-time"></time>'
PUBLISHED_TIME = re.compile(r'<time class="updated-time" datetime="[^"]+">[^<]+</time>')

INLINE_MARKUP = r"(?<!`)`([^`\n]+)`(?!`)|(?<!\*)\*\*([^*\n]+)\*\*(?!\*)"
WORD = r"\b[^\W\d]\w*(?:\.[^\W\d]\w*)*(?:\(\))?"
INLINE_TOKEN = re.compile(INLINE_MARKUP + "|" + WORD)

# Skip explicit markup when looking for a source label or the end of its sentence.
SOURCE_NOTE = re.compile(
    INLINE_MARKUP + r"|(?:^|(?<=[.!?\n]))[ \t]*(?P<label>Źródł[oa]:|Sources?:)[ \t]+"
    r"(?P<body>(?:`[^`\n]+`|\*\*[^*\n]+\*\*|[^.!?`\n]|[.!?](?=\S))+[.!?]?)"
)
LINE_LABEL = r"(?:wiersz(?:e|u|ach)?|lines?)"
LINE_RANGE = r"\d+(?:[-–]\d+)?"
FILE_REFERENCE = rf"(?:(?:[A-Za-z]:)?[/\\])?(?:[\w.-]+[/\\])*[\w-]+(?:\.[\w-]+)+(?::{LINE_RANGE})?"
SOURCE_TOKEN = re.compile(
    rf"{INLINE_MARKUP}|(?P<reference>{WORD}(?=[ \t]+\({LINE_LABEL}[ \t]+\d)|{FILE_REFERENCE})"
    rf"|(?P<location>\b{LINE_LABEL}[ \t]+{LINE_RANGE}(?:(?:,[ \t]*|[ \t]+(?:i|and)[ \t]+){LINE_RANGE})*)"
    rf"|{WORD}"
)

ICON_PATHS = {
    "report": "M5 3h10l4 4v14H5z M14 3v5h5 M8 12h8 M8 16h6",
    "workflow": "M4 4h5v5H4z M15 15h5v5h-5z M6.5 9v8.5H15",
    "plan": "M4 6l1.5 1.5L9 4 M12 6h8 M4 13l1.5 1.5L9 11 M12 13h8 M5 20h3 M12 20h8",
    "requirements": "M8 5H5v16h14V5h-3 M9 3h6v4H9z M8 11h8 M8 15h6",
    "findings": "M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0z M15 15l6 6",
    "assumptions": "M9 17c0-3-4-4-4-8a7 7 0 0 1 14 0c0 4-4 5-4 8z M9 20h6 M11 22h2",
    "steps": "M3 19h6v-6h6V7h6 M15 3h6v6",
    "acceptance": "M21 12a9 9 0 1 1-18 0 9 9 0 1 1 18 0z M7.5 12l3 3 6-6",
    "plan-section": "M5 5v10h13m-4-4 4 4-4 4",
    "decision": "M12 2.5 21.5 12 12 21.5 2.5 12z M8 12l3 3 5-6",
    "accepted-risk": "M12 3 22 20H2z M12 9v5 M12 17v.2",
    "clock": "M21 12a9 9 0 1 1-18 0 9 9 0 0 1 18 0z M12 6.5V12l3.5 2",
    "skip": "M5 5l14 14 M19 5 5 19",
    "check": "M4 12l5 5L20 6",
}

VERDICT_ICONS = {"waiting": "clock", "fixed": "check", "skipped": "skip", "clean": "acceptance", "open": "findings"}


def section_icon(key):
    return (
        '<svg class="section-icon" viewBox="0 0 24 24" aria-hidden="true" focusable="false">'
        f'<path d="{ICON_PATHS[key]}"/></svg>'
    )


def tables(path):
    """Read only dedicated Report sections. Ignore private notes and fenced code."""
    result = {}
    if not path.is_file():
        return result
    heading = None
    fence = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        marker = re.match(r"^(`{3,}|~{3,})", line)
        if marker:
            token = marker[1]
            if fence is None:
                fence = token
            elif token[0] == fence[0] and len(token) >= len(fence) and line == token:
                fence = None
            continue
        if fence:
            continue
        if re.match(r"^#{1,6}\s", line):
            heading = line[3:] if line.startswith("## Report ") else None
            if heading and heading in result:
                raise ValueError(f"{path.name}: duplicate {heading}")
            if heading:
                result[heading] = []
        elif heading and line.startswith("|") and line.endswith("|"):
            row = [cell.strip().replace(r"\|", "|") for cell in re.split(r"(?<!\\)\|", line[1:-1])]
            result[heading].append(row)
    return result


def rows(data, heading, columns):
    table = data.get("Report " + heading, [])
    if not table:
        return []
    if (table[0] != columns or len(table) < 2 or len(table[1]) != len(columns)
            or any(not re.fullmatch(r":?-{3,}:?", cell) for cell in table[1])):
        raise ValueError(f"Invalid Report {heading} table header; expected {columns}")
    for row in table[2:]:
        if len(row) != len(columns):
            raise ValueError(f"Invalid Report {heading} row; escape literal pipes with a backslash")
    return table[2:]


def fields(data, name):
    pairs = rows(data, name, ["Key", "Value"])
    if len(dict(pairs)) != len(pairs):
        raise ValueError(f"Duplicate Report {name} key")
    return dict(pairs)


def stage_number(value):
    if value not in [str(i) for i in range(1, 11)]:
        raise ValueError(f"Invalid stage number: {value}")
    return int(value)


def legacy_reviewers(finding):
    prefix, separator, _ = finding.partition(":")
    if not separator:
        return ()
    names = {name.casefold(): key for key, name in REVIEWERS.items()}
    names.update({key: key for key in REVIEWERS})
    named_authors = prefix.replace("**", "").casefold().strip()
    authors = re.split(r"\s+(?:and|i)\s+|\s*,\s*", named_authors)
    if any(author not in names for author in authors):
        return ()
    return tuple(dict.fromkeys(names[author] for author in authors))


def read_review(progress):
    columns = ["Status", "Priority", "Reviewers", "Finding", "Outcome"]
    has_priority = [column for column in columns if column != "Reviewers"]
    unranked = ["Status", "Finding", "Outcome"]
    header = progress.get("Report review", [])[:1]
    if header == [unranked]:
        data = [
            (status, "", "", finding, outcome)
            for status, finding, outcome in rows(progress, "review", unranked)
        ]
    elif header == [has_priority]:
        data = [
            (status, priority, "", finding, outcome)
            for status, priority, finding, outcome in rows(progress, "review", has_priority)
        ]
    else:
        data = rows(progress, "review", columns)

    review = []
    for status, priority, authors, finding, outcome in data:
        if status not in VERDICT_ICONS or not finding or not outcome:
            raise ValueError("Report review requires a valid status, finding, and outcome")
        allowed_priorities = ("",) if status == "clean" else REVIEW_PRIORITIES
        if header != [unranked] and priority not in allowed_priorities:
            raise ValueError("Use high, mid, or low for a review finding and leave clean reviews unranked")
        if header == [columns]:
            reviewers = tuple(author.strip() for author in authors.split(","))
            if not all(author in REVIEWERS for author in reviewers) or len(set(reviewers)) != len(reviewers):
                raise ValueError("Report review requires kopernik, malysz, or both, separated by a comma")
        else:
            reviewers = legacy_reviewers(finding)
        review.append((status, priority, reviewers, finding, outcome))
    priority_order = (*REVIEW_PRIORITIES, "")
    return sorted(review, key=lambda row: priority_order.index(row[1]))


def read_task(task):
    progress = tables(task / "progress.md")
    info = fields(progress, "overview")
    for name in ("Language", "Title", "Current", "Next"):
        if not info.get(name):
            raise ValueError(f"Fill 'Report overview / {name}' in progress.md before rendering")
    states = {}
    for number, state in rows(progress, "stages", ["Stage", "State"]):
        n = stage_number(number)
        if n in states or state not in STATES:
            raise ValueError(f"Invalid or duplicate stage: {number}, {state}")
        states[n] = state
    if set(states) != set(range(1, 11)):
        raise ValueError("Report stages must list all ten stages")
    current = [n for n, state in states.items() if state in ("active", "blocked", "waiting")]
    if len(current) != 1 and not (not current and all(s in ("done", "skipped") for s in states.values())):
        raise ValueError("Mark one current stage, or mark every stage done or skipped")
    events = {"decision": [], "accepted-risk": []}
    for number, kind, summary in rows(progress, "events", ["Stage", "Kind", "Summary"]):
        if kind not in EVENTS or not summary:
            raise ValueError("Report events require a kind and a public summary")
        section = "accepted-risk" if kind == "accepted-risk" else "decision"
        events[section].append((stage_number(number), kind, summary))
    return info, states, events, read_review(progress), fields(progress, "labels")


def inline_text(value, tokens=INLINE_TOKEN):
    def format_token(match):
        code, name = match[1], match[2]
        if code is not None:
            return f"<code>{code}</code>"
        if name is not None:
            return f"<strong>{name}</strong>"
        if match.lastgroup == "location":
            return f'<span class="source-lines">{match[0]}</span>'

        # Older records contain bare symbols. Leave ambiguous words to the author.
        word = match[0]
        if (
            match.lastgroup == "reference"
            or word in {"true", "false", "null", "bool"}
            or "_" in word
            or word.endswith("()")
            or re.search(r"[a-z\d][A-Z]|[A-Z]{2}[a-z]", word)
        ):
            return f"<code>{word}</code>"
        return word

    return tokens.sub(format_token, escape(value))


def report_prose(value):
    parts = []
    end = 0

    for note in SOURCE_NOTE.finditer(value):
        if note["label"] is None:
            continue

        parts.append(inline_text(value[end:note.start("label")]))
        reference = inline_text(note["body"], SOURCE_TOKEN)
        parts.append(f'<span class="source-note"><strong>{note["label"]}</strong> {reference}</span>')
        end = note.end()

    parts.append(inline_text(value[end:]))
    return "".join(parts)


PLAN_HEADINGS = (
    ("accepted-risk", r"\b(?:risks?|ryzyk[oa])\b"),
    ("acceptance", r"\b(?:acceptance criteria|kryteria odbioru)\b"),
    ("assumptions", r"\b(?:assumptions?|założenia)\b"),
    ("findings", r"\b(?:findings|ustalenia)\b"),
    ("steps", r"\b(?:steps|kroki)\b"),
    ("requirements", r"\b(?:requirements|wymagania)\b"),
)


def plan_section_header(title):
    if title == "TL;DR":
        return '<section class="plan-section plan-tldr"><h4>TL;DR</h4>'

    icon = "plan-section"
    for key, pattern in PLAN_HEADINGS:
        if re.search(pattern, title, re.I):
            icon = key
            break
    return f'<section class="plan-section"><h4>{section_icon(icon)}{inline_text(title)}</h4>'


def plan_blocks(markdown):
    # Blank lines inside a diagram are part of its layout.
    fence = re.compile(r"^```text\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
    for index, part in enumerate(fence.split(markdown)):
        if index % 2:
            yield "diagram", part.removesuffix("\n")
        else:
            for block in re.split(r"\n[ \t]*\n+", part.strip()):
                yield "prose", block


def plan_body(markdown, task, version):
    blocks = []
    has_section = False

    for kind, block in plan_blocks(markdown):
        if kind == "diagram":
            blocks.append(f'<pre class="plan-diagram">{escape(block)}</pre>')
            continue

        rules = re.fullmatch(r"\[([^\]\n]+)\]\((rules-v[1-9][0-9]*\.md)\)", block)
        if rules:
            label, filename = rules.groups()
            if filename != f"rules-v{version}.md":
                raise ValueError(f"Plan v{version} must link to rules-v{version}.md")
            if not (task / filename).is_file():
                raise ValueError(f"Missing plan rules: {filename}")
            blocks.append(f'<p><a href="{filename}">{escape(label)}</a></p>')
            continue

        image = re.fullmatch(r"!\[([^\]\n]+)\]\(([A-Za-z0-9_-]+\.png)\)", block)
        if image:
            alt, filename = image.groups()
            if not (task / filename).is_file():
                raise ValueError(f"Missing plan image: {filename}")
            blocks.append(f'<img class="plan-image" src="{filename}" alt="{escape(alt)}">')
            continue

        heading = re.fullmatch(r"## (.+)", block)
        if heading:
            if has_section:
                blocks.append("</section>")

            has_section = True
            blocks.append(plan_section_header(heading[1]))
            continue

        lines = block.splitlines()
        unordered = [re.fullmatch(r"- (.+)", line) for line in lines]
        ordered = [re.fullmatch(r"[1-9][0-9]*\. (.+)", line) for line in lines]
        if lines and (all(unordered) or all(ordered)):
            tag, items = ("ul", unordered) if all(unordered) else ("ol", ordered)
            items_html = "".join(f"<li>{report_prose(item[1])}</li>" for item in items)
            blocks.append(f'<{tag} class="items">{items_html}</{tag}>')
        elif block:
            blocks.append(f"<p>{report_prose(block)}</p>")

    if has_section:
        blocks.append("</section>")

    return "".join(blocks)


def plan_paths(task):
    versions = sorted(path for path in task.glob("plan-v*.md") if PLAN_FILENAME.fullmatch(path.name))
    return [task / "plan.md", *versions]


def read_plan(path):
    title, _, rest = path.read_text(encoding="utf-8").lstrip().partition("\n")
    metadata, _, body = rest.lstrip().partition("\n")
    numbered = PLAN_TITLE.fullmatch(title)
    status = PLAN_STATUS.fullmatch(metadata)
    filename = PLAN_FILENAME.fullmatch(path.name)
    if filename or status:
        if not numbered:
            raise ValueError(f"{path.name} must start with '# Plan vN'")
        if filename and filename[1] != numbered[1]:
            raise ValueError(f"{path.name} must match its plan title: {title[2:]}")
        if not status:
            raise ValueError(f"{path.name} must give plan-status as draft, pending, or approved")
        body_lines = (line.strip() for line in body.splitlines())
        if not any(line and not re.fullmatch(r"#{1,6}(?:[ \t]+.*)?", line) for line in body_lines):
            raise ValueError(f"{path.name} must contain public plan content below its title")
        return int(numbered[1]), status[1], body, None

    # Older plans mix public steps with private notes outside the report table.
    legacy = tables(path)
    if metadata.startswith("<!-- plan-status") or (numbered and not legacy.get("Report plan")):
        raise ValueError(f"{path.name} must give plan-status as draft, pending, or approved")
    steps = rows(legacy, "plan", ["Revision", "Step"])
    if not steps:
        if not title:
            raise ValueError(f"{path.name} is empty")
        return None

    revision = steps[0][0]
    if not re.fullmatch(r"[1-9][0-9]*", revision) or any(rev != revision or not step for rev, step in steps):
        raise ValueError("Report plan must contain steps from one numbered plan")
    recorded = LEGACY_PLAN_REVISION.fullmatch(metadata)
    if any(match and match[1] != revision for match in (numbered, recorded)):
        raise ValueError(f"{path.name} must agree with the revision in Report plan")
    return int(revision), recorded[2] if recorded else "", "", steps


def render_plans(task, label, *, planning_skipped):
    icon = section_icon("plan")
    plans = {}
    for path in plan_paths(task):
        if path.is_file():
            plan = read_plan(path)
            if plan:
                version, status, markdown, steps = plan
                plans[version] = status, markdown, steps

    latest = max(plans, default=None)
    cards = []
    for version, (status, markdown, steps) in sorted(plans.items()):
        heading = f"Plan v{version}"
        if status:
            heading += f' <small>{label("plan-" + status)}</small>'
        if steps:
            items = "".join(f"<li>{report_prose(step)}</li>" for _, step in steps)
            body = f'<ol class="items">{items}</ol>'
        else:
            body = plan_body(markdown, task, version)
        opened = " open" if version == latest else ""
        cards.append(
            f'<details class="card plan" id="plan-v{version}"{opened}><summary><h3>{icon}{heading}</h3></summary>'
            f'<div class="plan-body">{body}</div></details>'
        )
    if cards:
        content = f'<h2 class="plan-history-heading">{label("plan-history")}</h2>' + "".join(cards)
    elif planning_skipped:
        return ""
    else:
        content = (
            f'<section class="card"><h2>{icon}{label("plan")}</h2><p class="empty">{label("empty-plan")}</p></section>'
        )
    return f'<div class="plan-history" id="plan">{content}</div>'


def project_name(task):
    task = task.resolve()
    if task.parent.match(".husarz/tasks"):
        return task.parents[2].name

    for directory in (task, *task.parents):
        if (directory / ".git").exists():
            return directory.name
    return task.name


def render(task):
    info, states, events, review, overrides = read_task(task)
    lang = info["Language"].lower().strip()
    catalog = json.loads((ASSETS / "labels.json").read_text(encoding="utf-8"))
    base = catalog.get(lang.split("-")[0])
    required_labels = {key for key in catalog["en"] if not key.startswith(("plan-", "review-", "event-", "updated"))}
    if not base and (not overrides.keys() >= required_labels or not {"event-change", "change"} & overrides.keys()):
        raise ValueError("Provide localized Report labels for this language (see report.md)")
    labels = dict(base or {})
    labels.update(overrides)
    labels.setdefault("plan-history", labels["plan"])
    for status in ("draft", "pending", "approved"):
        key = "plan-" + status
        labels.setdefault(key, catalog["en"][key])
    labels.setdefault("event-decision", labels["decision"])
    if "event-change" not in labels:
        labels["event-change"] = labels["change"]

    def label(key):
        if key not in labels:
            raise ValueError(f"Provide a localized Report labels value for {key} (see report.md)")
        return escape(labels[key])

    def tile(badge, body, caption="", priority="", status="", kind="", authors=""):
        status_attr = f' data-status="{status}"' if status else ""
        badge_class = "tile-priority" if priority else "tile-badge"
        heading = f'<span class="{badge_class}">{badge}</span>' if badge else ""
        if caption:
            heading += f" · {caption}"
        if heading:
            heading = f"<small>{heading}</small>"
        if authors:
            heading = f'<div class="tile-review-header">{heading}<div class="tile-reviewers">{authors}</div></div>'
        verdict = ""
        if status:
            icon = section_icon(VERDICT_ICONS[status])
            verdict = f'<div class="tile-verdict">{icon}{label("review-" + status)}</div>'
        priority_attr = f' data-priority="{priority}"' if priority else ""
        kind_attr = f' data-kind="{kind}"' if kind else ""
        return f'<li class="tile"{status_attr}{priority_attr}{kind_attr}>{heading}{body}{verdict}</li>'

    def event_card(section):
        items = "".join(
            tile(
                f"#{number}", f"<p>{report_prose(summary)}</p>",
                f'{label("event-" + kind)} · {label(f"stage{n}")}' if section == "decision" else label(f"stage{n}"),
                kind=kind,
            )
            for number, (n, kind, summary) in enumerate(events[section], 1)
        )
        content = f'<ol class="tiles">{items}</ol>' if items else f'<p class="empty">{label("empty-" + section)}</p>'

        return (
            f'<section class="card" data-event="{section}"><h2>{section_icon(section)}{label(section)}</h2>'
            f'{content}</section>'
        )

    current_stage = next(
        (n for n, state in states.items() if state in ("active", "waiting", "blocked")),
        None
    )
    highlighted_stage = current_stage or max(
        (n for n, state in states.items() if state == "done"),
        default=None
    )

    def stage_item(n):
        key = f"stage{n}"
        state = states[n]
        current = ' aria-current="step"' if n == current_stage else ''
        title_tag = "strong" if n == highlighted_stage else "span"

        if state == "done":
            marker = (
                f'<span class="step" role="img" aria-label="{label(state)}">'
                '<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">'
                '<path d="m2.5 8 3.75 3.75 7.25-7.5" fill="none" stroke="currentColor" '
                'stroke-width="2.25" stroke-linecap="round" stroke-linejoin="round"/></svg></span>'
            )
            status = ""
        else:
            marker = f'<span class="step">{n}</span>'
            status = f'<small>{label(state)}</small>'

        return (
            f'<li data-status="{state}"{current}>{marker}'
            f'<div class="stage-title"><{title_tag}>{label(key)}</{title_tag}>{status}</div></li>'
        )

    stage_list = "".join(stage_item(n) for n in range(1, 11))
    plan_html = render_plans(task, label, planning_skipped=states[3] == "skipped")
    if review:
        reviewer_ids = set()
        for _, _, authors, _, _ in review:
            reviewer_ids.update(authors)
        portraits = {}
        for author in reviewer_ids:
            name = REVIEWERS[author]
            source = b64encode((ASSETS / f"{author}.jpg").read_bytes()).decode("ascii")
            portraits[author] = f'<img src="data:image/jpeg;base64,{source}" alt="{name}" title="{name}">'
        findings = "".join(
            tile(
                label("review-priority-" + priority) if priority else "",
                f"<p><strong>{report_prose(finding)}</strong></p><p>{report_prose(outcome)}</p>",
                priority=priority,
                status=status,
                authors="".join(portraits[author] for author in authors),
            )
            for status, priority, authors, finding, outcome in review
        )
        review_body = f'<ul class="tiles">{findings}</ul>'
    else:
        state = states[8]
        message = label(state)
        if state == "pending" and "review-planned" in labels:
            message = label("review-planned")
        elif "review-unreported" in labels:
            message += ". " + label("review-unreported")
        review_body = f'<p class="empty">{message}</p>'
    review_title = label("review-title" if "review-title" in labels else "stage8")
    review_html = (
        f'<section class="card" data-event="review"><h2>{section_icon("findings")}{review_title}</h2>'
        f'{review_body}</section>'
    )
    tab_title = re.sub(INLINE_MARKUP, lambda match: match[1] or match[2], info["Title"])
    updated = label("updated") + " " if "updated" in labels else ""

    rider = (ASSETS / "wings.svg").read_text(encoding="utf-8")
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    body = f'''<!doctype html>
<html lang="{escape(lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><title>{escape(tab_title)} · Husarz</title><style>{css}</style></head>
<body><div class="layout"><aside class="rail" aria-labelledby="workflow-title">
<div class="brand-block"><div class="brand">{rider}<span>Husarz</span></div><p class="application">{escape(project_name(task))}</p></div>
<h2 class="rail-heading" id="workflow-title">{section_icon("workflow")}{label("workflow")}</h2>
<ol class="stages" tabindex="0">{stage_list}</ol>
</aside><main class="content" tabindex="0" aria-labelledby="report-title"><header class="summary">
<div class="summary-meta"><p class="eyebrow">{section_icon("report")}{label("report")}</p>
<p class="publication">{section_icon("clock")}{updated}{PUBLICATION_TIME}</p></div>
<h1 id="report-title">{inline_text(info["Title"])}</h1><p class="subtitle">{report_prose(info.get("Goal", ""))}</p></header>
{plan_html}{review_html}{event_card("decision")}{event_card("accepted-risk")}
</main></div>'''
    # The generated page and the tiny revision signal survive agent restarts.
    script = (ASSETS / "refresh.js").read_text(encoding="utf-8")
    version = hashlib.sha256((body + script).encode()).hexdigest()
    html = body + "<script>" + script.replace("__REPORT_VERSION__", version) + "</script></body></html>\n"
    return version, html


def replace_file(path, text):
    with tempfile.NamedTemporaryFile(dir=path.parent, mode="w", encoding="utf-8", delete=False) as temp:
        try:
            temp.write(text)
            temp.close()
            os.replace(temp.name, path)
        finally:
            if os.path.exists(temp.name):
                os.unlink(temp.name)


@contextmanager
def publication_lock(task):
    # Keep one lock file for all publishers. The OS releases its lock when a process exits.
    with (task / ".report.lock").open("a+b") as lock:
        if os.name == "nt":
            import msvcrt

            lock.seek(0)
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
            try:
                yield
            finally:
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(lock, fcntl.LOCK_EX)
            yield


def _publish(task):
    version, html = render(task)
    page = task / PAGE_NAME
    revision = task / REVISION_NAME
    signal = f'window.husarzReportVersion = "{version}";\n'
    page_exists = page.is_file()
    revision_exists = revision.is_file()
    existing = page.read_text(encoding="utf-8", errors="replace") if page_exists else ""
    content, published_times = PUBLISHED_TIME.subn(PUBLICATION_TIME, existing, count=1)
    # A previous build may have written the page before a signal write failed.
    if not published_times or content != html:
        timestamp = datetime.fromtimestamp(time.time(), timezone.utc).isoformat(timespec="seconds")
        published = f'<time class="updated-time" datetime="{timestamp}">{timestamp}</time>'
        replace_file(page, html.replace(PUBLICATION_TIME, published, 1))
    if not revision_exists or revision.read_text(encoding="utf-8", errors="replace") != signal:
        replace_file(revision, signal)
    return not (page_exists and revision_exists)


def build(task):
    with publication_lock(task):
        return _publish(task)


def output_signature(task):
    files = []
    for name in (PAGE_NAME, REVISION_NAME):
        try:
            stat = (task / name).stat()
        except FileNotFoundError:
            files.append(None)
        else:
            files.append((stat.st_ino, stat.st_mtime_ns, stat.st_size))
    return tuple(files)


def watch_checkpoint(task, previous):
    with publication_lock(task):
        inputs = tuple(
            (path.name, path.read_bytes() if path.is_file() else None)
            for path in (task / "progress.md", *plan_paths(task))
        )
        if (inputs, output_signature(task)) == previous:
            return previous, None
        creating = _publish(task)
        return (inputs, output_signature(task)), creating


def open_report(page):
    try:
        return webbrowser.open(page.as_uri())
    except (OSError, webbrowser.Error):
        return False


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", type=Path)
    parser.add_argument("--open-on-create", action="store_true", help="Open the first report in the default browser.")
    parser.add_argument("--watch", action="store_true", help="Watch manual Markdown edits until interrupted.")
    args = parser.parse_args()
    previous = None
    while True:
        try:
            if args.watch:
                previous, creating = watch_checkpoint(args.task, previous)
            else:
                creating = build(args.task)
            if creating is not None:
                page = args.task.resolve() / PAGE_NAME
                print(page, flush=True)
                if creating and args.open_on_create and not open_report(page):
                    print("Could not open the report in the default browser.", file=sys.stderr)
        except (ValueError, OSError) as error:
            if not args.watch:
                parser.exit(1, f"{error}\n")
            if str(error) != previous:
                print(error, flush=True)
            previous = str(error)
        if not args.watch:
            if os.environ.get("CODEX_THREAD_ID"):
                from context_usage import check

                print(json.dumps(check(args.task)), flush=True)
            break
        time.sleep(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
