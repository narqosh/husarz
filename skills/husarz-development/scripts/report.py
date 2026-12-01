"""Build a standalone, live-updating local task report from its Markdown records."""

import argparse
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
STATES = ("pending", "active", "waiting", "blocked", "done", "skipped")
EVENTS = ("decision", "change", "accepted-risk")
REVIEW_PRIORITIES = ("high", "mid", "low")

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
    "change": "M3 7h17m-4-4 4 4-4 4 M21 17H4m4-4-4 4 4 4",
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
    events = {kind: [] for kind in EVENTS}
    sequence = 0
    for number, kind, summary in rows(progress, "events", ["Stage", "Kind", "Summary"]):
        if kind not in events or not summary:
            raise ValueError("Report events require a kind and a public summary")
        if kind in ("decision", "change"):
            sequence += 1
            entry = sequence
        else:
            entry = len(events[kind]) + 1
        events[kind].append((entry, stage_number(number), summary))
    columns = ["Status", "Finding", "Outcome"]
    legacy_review = progress.get("Report review", [])[:1] == [columns]
    if legacy_review:
        review = [(status, "", finding, outcome) for status, finding, outcome in rows(progress, "review", columns)]
    else:
        review = rows(progress, "review", ["Status", "Priority", "Finding", "Outcome"])
    for status, priority, finding, outcome in review:
        if status not in ("open", "waiting", "fixed", "skipped", "clean") or not finding or not outcome:
            raise ValueError("Report review requires a valid status, finding, and outcome")
        if not legacy_review and priority not in (("",) if status == "clean" else REVIEW_PRIORITIES):
            raise ValueError("Use high, mid, or low for a review finding and leave clean reviews unranked")
    priority_order = (*REVIEW_PRIORITIES, "")
    review.sort(key=lambda row: priority_order.index(row[1]))
    return info, states, events, review, fields(progress, "labels")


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
        return '<section class="plan-section plan-tldr"><h3>TL;DR</h3>'

    icon = "plan-section"
    for key, pattern in PLAN_HEADINGS:
        if re.search(pattern, title, re.I):
            icon = key
            break
    return f'<section class="plan-section"><h3>{section_icon(icon)}{inline_text(title)}</h3>'


def plan_blocks(markdown):
    # Blank lines inside a diagram are part of its layout.
    fence = re.compile(r"^```text\n(.*?)^```[ \t]*$", re.MULTILINE | re.DOTALL)
    for index, part in enumerate(fence.split(markdown)):
        if index % 2:
            yield "diagram", part.removesuffix("\n")
        else:
            for block in re.split(r"\n[ \t]*\n+", part.strip()):
                yield "prose", block


def plan_body(markdown, task):
    blocks = []
    has_section = False

    for kind, block in plan_blocks(markdown):
        if kind == "diagram":
            blocks.append(f'<pre class="plan-diagram">{escape(block)}</pre>')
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


def render_plan(path, label):
    icon = section_icon("plan")

    def details(heading, body):
        return (
            f'<details class="card plan" id="report-plan"><summary><h2>{icon}{heading}</h2></summary>'
            f'<div class="plan-body">{body}</div></details>'
        )

    legacy = {}
    if path.is_file():
        title, _, rest = path.read_text(encoding="utf-8").lstrip().partition("\n")
        metadata, _, body = rest.lstrip().partition("\n")
        numbered = re.fullmatch(r"# Plan v[1-9][0-9]*", title)
        status = re.fullmatch(r"<!-- plan-status: (draft|pending|approved) -->", metadata)
        if status:
            if not numbered:
                raise ValueError("plan.md must start with '# Plan vN'")

            heading = f'{title[2:]} <small>{label("plan-" + status[1])}</small>'
            return details(heading, plan_body(body, path.parent))

        # Older plans mix public steps with private notes outside the report table.
        legacy = tables(path)
        if metadata.startswith("<!-- plan-status") or (numbered and not legacy.get("Report plan")):
            raise ValueError("plan.md must give plan-status as draft, pending, or approved")

    steps = rows(legacy, "plan", ["Revision", "Step"])
    revisions = {rev for rev, step in steps}
    if len(revisions) > 1 or any(not re.fullmatch(r"[1-9][0-9]*", rev) or not step for rev, step in steps):
        raise ValueError("Report plan must contain steps from one numbered plan")
    if steps:
        items = "".join(f"<li>{report_prose(step)}</li>" for _, step in steps)
        return details(f"Plan v{steps[0][0]}", f'<ol class="items">{items}</ol>')

    return f'<section class="card"><h2>{icon}{label("plan")}</h2><p class="empty">{label("empty-plan")}</p></section>'


def render(task):
    info, states, events, review, overrides = read_task(task)
    lang = info["Language"].lower().strip()
    catalog = json.loads((ASSETS / "labels.json").read_text(encoding="utf-8"))
    base = catalog.get(lang.split("-")[0])
    required_labels = {key for key in catalog["en"] if not key.startswith(("plan-", "review-"))}
    if not base and not overrides.keys() >= required_labels:
        raise ValueError("Provide localized Report labels for this language (see report.md)")
    labels = dict(base or {})
    labels.update(overrides)

    def label(key):
        if key not in labels:
            raise ValueError(f"Provide a localized Report labels value for {key} (see report.md)")
        return escape(labels[key])

    def tile(badge, body, caption="", priority="", status=""):
        status_attr = f' data-status="{status}"' if status else ""
        badge_class = "tile-priority" if priority else "tile-badge"
        heading = f'<span class="{badge_class}">{badge}</span>' if badge else ""
        if caption:
            heading += f" · {caption}"
        if heading:
            heading = f"<small>{heading}</small>"
        verdict = ""
        if status:
            icon = section_icon(VERDICT_ICONS[status])
            verdict = f'<div class="tile-verdict">{icon}{label("review-" + status)}</div>'
        priority_attr = f' data-priority="{priority}"' if priority else ""
        return f'<li class="tile"{status_attr}{priority_attr}>{heading}{body}{verdict}</li>'

    def event_card(kind):
        items = "".join(
            tile(f"#{number}", f"<p>{report_prose(summary)}</p>", label(f"stage{n}"))
            for number, n, summary in events[kind]
        )
        content = f'<ol class="tiles">{items}</ol>' if items else f'<p class="empty">{label("empty-" + kind)}</p>'

        return f'<section class="card" data-event="{kind}"><h2>{section_icon(kind)}{label(kind)}</h2>{content}</section>'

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
    plan_html = render_plan(task / "plan.md", label)
    if review:
        findings = "".join(
            tile(
                label("review-priority-" + priority) if priority else "",
                f"<p><strong>{report_prose(finding)}</strong></p><p>{report_prose(outcome)}</p>",
                priority=priority,
                status=status,
            )
            for status, priority, finding, outcome in review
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

    rider = (ASSETS / "wings.svg").read_text(encoding="utf-8")
    css = (ASSETS / "style.css").read_text(encoding="utf-8")
    body = f'''<!doctype html>
<html lang="{escape(lang)}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="referrer" content="no-referrer"><title>{escape(tab_title)} · Husarz</title><style>{css}</style></head>
<body><div class="layout"><aside class="rail" aria-labelledby="workflow-title"><div class="brand">{rider}<span>Husarz</span></div>
<h2 class="rail-heading" id="workflow-title">{section_icon("workflow")}{label("workflow")}</h2>
<ol class="stages" tabindex="0">{stage_list}</ol>
</aside><main class="content" tabindex="0" aria-labelledby="report-title"><header class="summary">
<p class="eyebrow">{section_icon("report")}{label("report")}</p>
<h1 id="report-title">{inline_text(info["Title"])}</h1><p class="subtitle">{report_prose(info.get("Goal", ""))}</p></header>
{plan_html}{review_html}{event_card("decision")}{event_card("change")}{event_card("accepted-risk")}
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


def build(task):
    version, html = render(task)
    page = task / "report.html"
    revision = task / "report-version.js"
    signal = f'window.husarzReportVersion = "{version}";\n'
    creating = not (page.is_file() and revision.is_file())
    if creating or revision.read_text(encoding="utf-8") != signal:
        replace_file(page, html)
        replace_file(revision, signal)
    return creating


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
            signature = tuple(p.read_bytes() if p.is_file() else None for p in
                              (args.task / "progress.md", args.task / "plan.md"))
            if signature != previous:
                creating = build(args.task)
                page = args.task.resolve() / "report.html"
                print(page, flush=True)
                if creating and args.open_on_create and not open_report(page):
                    print("Could not open the report in the default browser.", file=sys.stderr)
            previous = signature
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
