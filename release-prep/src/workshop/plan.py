"""Map decoded values to narrow wire permissions, then enumerate individual review sites."""
import re
from collections import Counter
from release_prep import archive_rules, edits, native, rescan, scope
from release_prep.checks import Stop, require, fingerprint, parse
from release_prep.scope import INDEX
from .catalog import utc

KINDS = ("project", "name", "unit", "contact")
KEYS = ("ROOT", "PERSON", "UNIT", "CONTACT")
INPUTS = tuple(field for name in KINDS for field in (name, name + " replacement")) + (
    "review term", "external discussion omitted")


def fields(rows):
    """Each anchor belongs to one physical record or one validated mirror pair."""
    for name, log in rows.items():
        turn = 0
        for line, row in enumerate(log, 1):
            if name == INDEX:
                yield name, line, "/thread_name", None, row["thread_name"], 0, line, "title"
                continue
            p = row["payload"]
            typ = p.get("type")
            if row["type"] == "turn_context":
                turn += 1
            if row["type"] in ("session_meta", "turn_context"):
                yield name, line, "/payload/cwd", None, p["cwd"], turn, line, "directory"
            elif typ == "message":
                role = p["role"]
                if role == "assistant":
                    last = line
                yield name, line, native.USER, None, native.message(p, role), turn, line, role
            elif typ == "task_complete":
                yield (name, line, "/payload/last_agent_message", None,
                       p["last_agent_message"], turn, last, "assistant")
            elif typ == "user_message":
                yield name, line, "/payload/message", None, p["message"], turn, line-1, "user"
            elif typ == "function_call":
                args = parse(p["arguments"])
                for key in ("workdir", "cmd"):
                    yield (name, line, "/payload/arguments", "/" + key, args[key],
                           turn, line, key)
            elif typ == "function_call_output":
                yield name, line, "/payload/output", None, p["output"], turn, line, "output"


def locations(text, word):
    return [m.start() for m in re.finditer("(?=" + re.escape(word) + ")", text)]


def check_term_sites(rows, word, groups):
    """Match each decoded occurrence to one displayed site, including mirrors."""
    pending = Counter((s["file"], s["line"], s["field"], s["column"])
                      for group in groups if group["kind"] == "TERM" for s in group["sites"])
    require(pending, "TERM_SCOPE")

    def visit(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                require(word not in key, "TERM_SCOPE")
                visit(item, path + "/" + key.replace("~", "~0").replace("/", "~1"))
        elif isinstance(value, list):
            for index, item in enumerate(value):
                visit(item, path + "/" + str(index))
        elif isinstance(value, str):
            if path == "/payload/arguments" and is_call:
                # This field carries a second JSON document. Count its values once.
                visit(parse(value), path)
                return
            start = value.find(word)
            while start >= 0:
                site = name, line, path, start + 1
                require(pending[site] == 1, "TERM_SCOPE")
                del pending[site]
                start = value.find(word, start + 1)

    for name, log in rows.items():
        for line, row in enumerate(log, 1):
            is_call = (row.get("type") == "response_item" and
                       row["payload"].get("type") == "function_call")
            visit(row, "")
    require(not pending, "TERM_SCOPE")


def clean_edited(text, deny, field):
    try:
        probe = rescan.Probe(deny)
        probe.walk(text, field=field)
        require(not probe.hit, "RULES")
        for view in archive_rules.variants(text):
            folded = view.casefold()
            require(all(word.casefold() not in folded for word in deny), "RULES")
    except (Stop, archive_rules.Block, UnicodeError):
        raise Stop("RULES") from None


class Plan:
    def __init__(self, manifest, source, rows, answers):
        self.manifest = manifest
        self.source = source
        self.sel = manifest["selection"]
        self.answers = answers
        require(set(answers) == set(INPUTS) and
                all(type(v) is str and 0 < len(v) <= 256 and v == v.strip()
                    and v.isprintable() for v in answers.values()), "RULES")
        require(answers["external discussion omitted"] in ("yes", "unknown"), "RULES")
        term = answers["review term"]
        rules = {k: dict(find=answers[label], replace=answers[label + " replacement"])
                 for k,label in zip(KEYS, KINDS)}
        self.deny = [r["find"] for r in rules.values()]
        require(len({v.casefold() for v in self.deny + [term]}) == len(KEYS)+1, "AMBIGUOUS")
        require(all(old.casefold() not in r["replace"].casefold()
                    for r in rules.values() for old in self.deny), "RULES")
        self.mapping = {j:i for i,j,_ in manifest["index_map"]}
        self.groups = {}
        self.counts = Counter()
        permits = []
        for field in fields(rows):
            name,line,ptr,inner,text,turn,anchor,role = field
            spans = []
            for key in KEYS:
                rule = rules[key]
                hits = locations(text, rule["find"])
                require(len(hits) <= 1, "AMBIGUOUS")
                if not hits:
                    continue
                offset = hits[0]
                end = offset + len(rule["find"])
                require(all(offset >= b or end <= a for a,b in spans), "OVERLAP")
                spans.append((offset, end))
                label = key
                if role in ("directory", "workdir"):
                    require(key == "ROOT" and text == rule["find"], "RULES")
                elif key == "ROOT":
                    label = "PROJECT_TEXT"
                    rules[label] = rule
                item = dict(file=name, line=line, pointer=ptr, rule=label)
                if inner:
                    item["decoded_pointer"] = inner
                permits.append(item)
                self.add(field, key, offset, rule["find"], rule["replace"], 0)
        require(all(self.counts[k] for k in KEYS), "RULES")
        self.policy = dict(case=self.sel["case"], scope="synthetic", test_only=True,
                           literal_rules=rules, forbid_after=self.deny, allowed_edits=permits)
        scope.declarations(self.sel, self.policy)
        self.proposed = edits.prepare(source, self.policy)
        proposed = native.view(self.proposed)
        native.topology(self.sel, proposed, answers["project replacement"])
        edited = {(p["file"], p["line"], p["pointer"], p.get("decoded_pointer")) for p in permits}
        for field in fields(proposed):
            if field[:4] in edited:
                clean_edited(field[4], self.deny, (field[3] or field[2]).rsplit("/", 1)[-1])
            for n, offset in enumerate(locations(field[4], term)):
                self.add(field, "TERM", offset, term, term, n)
        check_term_sites(proposed, term, self.groups.values())
        require(len(self.groups) <= 256, "LIMIT")
        self.binding = fingerprint([manifest, answers, self.policy, list(self.groups.values())])
        self.ids = [fingerprint([self.binding, i, group]) for i,group in enumerate(self.groups.values())]
        self.stats = self.metrics(rows)
        self.note = self.scope_note(rows)

    def add(self, field, kind, offset, old, new, occurrence):
        name,line,ptr,inner,text,turn,anchor,role = field
        key = name, anchor, role, kind, occurrence
        cell = self.groups.setdefault(key, dict(kind=kind, role=role, turn=turn, old=old,
                                                 new=new, sites=[]))
        require(len(cell["sites"]) < 2 and len(self.groups) <= 256, "LIMIT")
        cell["sites"].append(dict(file=name, line=line, original=self.mapping[line] if name == INDEX
                                   else line, field=ptr+(inner or ""), column=offset+1,
                                   excerpt=text[max(0,offset-44):offset+len(old)+44],
                                   value_id=fingerprint(text)))
        self.counts[kind] += 1

    def metrics(self, rows):
        selected = len(self.sel["sessions"])
        by_kind = Counter((r["type"], r["payload"].get("type"), r["payload"].get("role"))
                          for name, log in rows.items() if name != INDEX for r in log)
        terms = sum(g["kind"] == "TERM" for g in self.groups.values())
        questions = by_kind["response_item","message","user"]
        return dict(selected=selected, edges=selected-1, files=len(rows),
                    lines=sum(map(len, rows.values())),
                    turns=by_kind["event_msg","task_started",None], questions=questions,
                    user_rows=questions+by_kind["event_msg","user_message",None],
                    answers=by_kind["response_item","message","assistant"],
                    tools=by_kind["response_item","function_call",None],
                    project=self.counts["ROOT"], names=self.counts["PERSON"],
                    units=self.counts["UNIT"], contacts=self.counts["CONTACT"],
                    edits=len(self.policy["allowed_edits"]), edit_groups=len(self.groups)-terms,
                    terms=self.counts["TERM"], term_groups=terms)

    def scope_note(self, rows):
        s = self.stats
        sessions = self.sel["sessions"]
        end = utc(rows[sessions[0]["file"]][-1]["timestamp"])
        later = bool(s["edges"]) and all(end < utc(rows[x["file"]][0]["timestamp"])
                                        for x in sessions[1:])
        words = ["# Private review copy", "",
                 "Synthetic Codex text logs only. Recheck this copy before reading it.",
                 "This document grants no permission to publish.", "",
                 "## Observed in the selected records", "",
                 f"Selected {s['selected']} of {self.manifest['available']} sessions. "
                 f"Excluded {self.manifest['available']-s['selected']}. "
                 f"One root and {s['edges']} direct child sessions.",
                 f"The logs contain {s['turns']} turns, {s['answers']} assistant messages "
                 f"and {s['tools']} paired tool exchange" + ("" if s["tools"] == 1 else "s") + "."]
        if later:
            words.append("The last recorded parent event precedes every child session. "
                         "There is no later parent message recording a return in this selection.")
        words.extend(["Parent links alone establish neither receipt nor adoption of a result.",
                      "", "## Researcher statement", "",
                      ("The researcher reports that a separate discussion is outside this collection."
                       if self.answers["external discussion omitted"] == "yes"
                       else "No statement about separate discussions was provided."),
                      "", "## Review boundaries", "",
                      f"The reviewer authorized {s['edits']} targeted changes to project locations, "
                      "personal names, organization names and contact details. "
                      f"Contextual review retained {s['terms']} occurrences of the flagged term.",
                      "Checks cover the selected text logs and this note. They do not cover "
                      "excluded bodies, external discussions, a site, translations or annotations. "
                      "Literal rules cannot certify that every sensitive detail has been found.", ""])
        return "\n".join(words).encode()
