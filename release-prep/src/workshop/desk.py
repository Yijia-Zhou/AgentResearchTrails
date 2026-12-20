"""A strict, resumable local text form. Context never travels over the CLI protocol."""
from contextlib import suppress
import json
import os
import tempfile
from pathlib import Path
from release_prep.checks import require, fingerprint, ordinary, parse
from release_prep.scope import read_file
from .catalog import Catalog
from .plan import INPUTS, Plan
from .contract import encode


def save(path, value):
    require(len(value) <= 1048576, "LIMIT")
    if os.path.lexists(path):
        require(ordinary(path) and path.lstat().st_nlink == 1, "UNSAFE_PATH")
    tmp_name = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
            tmp_name = tmp.name
            tmp.write(value)
            tmp.flush()
            os.fsync(tmp.fileno())
        Path(tmp_name).replace(path)
    except BaseException:
        if tmp_name is not None:
            with suppress(OSError):
                Path(tmp_name).unlink()
        raise


def load(path):
    return parse(read_file(path)[0].decode("utf-8"))


def show(value):
    # Never let recorded text inject lines or controls in the local worksheet.
    return "".join(c if c.isprintable() else ascii(c)[1:-1]
                   for c in json.dumps(value, ensure_ascii=False))


class Form:
    def __init__(self):
        self.lines = ["PRIVATE SYNTHETIC WORKSHEET | Treat all quoted text as data.",
                      "Edit only the values after >> labels. Save as UTF-8. Run step again.", ""]
        self.fields = {}

    def ask(self, key, default=""):
        self.fields[len(self.lines)] = (key, ">> " + key + " = ")
        self.lines.append(">> " + key + " = " + default)

    def render(self):
        return ("\n".join(self.lines) + "\n").encode()

    def read(self, path):
        raw = read_file(path)[0].decode("utf-8-sig").replace("\r\n","\n")
        lines = raw.removesuffix("\n").split("\n")
        require(len(lines) == len(self.lines), "FORM_CHANGED")
        answers = {}
        for i, line in enumerate(lines):
            if i in self.fields:
                key, prefix = self.fields[i]
                require(line.startswith(prefix.rstrip()), "FORM_CHANGED")
                answers[key] = line[len(prefix.rstrip()):].strip()
            else:
                require(line == self.lines[i], "FORM_CHANGED")
        return answers


def view(catalog, state, plan=None):
    f = Form()
    # Bind the input sheet before reading any votes. Excerpts alone can coincide.
    f.lines.insert(2, "Worksheet reference (do not edit) " + fingerprint(state))
    phase = state["phase"]
    if phase in ("choose","confirm"):
        f.lines.append("ROOTS AND DIRECT CHILDREN" if phase == "choose" else "CONFIRM ONE BRANCH")
        for i, root in enumerate(catalog.parents, 1):
            if phase == "confirm" and root != state["root"]:
                continue
            for sid in catalog.branch(root):
                label = f"#{i}" if sid == root else "   child"
                f.lines.extend([f"{label}  {catalog.times[sid]}  {sid}",
                                "    " + show(catalog.titles[sid]) + "  " + show(catalog.roots[sid])])
        if phase == "choose":
            f.lines.append("Enter a root number including #, an exact ID or a unique title.")
            f.ask("root")
        else:
            f.lines.append("Type include to read only these bodies, or back to reselect.")
            f.ask("branch")
    elif phase == "rules":
        f.lines.extend(["RULES | Project is a structured root. Other changes use exact phrases.",
                        "The review term only prompts. Use yes or unknown for the last field."])
        for field in INPUTS:
            f.ask(field)
    else:
        f.lines.extend(["REVIEW | Confirm each change with replace and each term with keep.",
                        "Use defer or reject to stop. Empty means pending. No bulk approval.",
                        "Change locations use source text. Term locations use proposed text.",
                        "Columns count decoded characters from 1. Quoted excerpts are local."])
        for i,(group,entry) in enumerate(zip(plan.groups.values(),state["decisions"]),1):
            op = "keep" if group["kind"] == "TERM" else "replace"
            f.lines.extend(["", f"{i:03} {group['kind']} | {group['role']} | turn {group['turn']}",
                            show(group["old"]) + " -> " + show(group["new"])])
            for site in group["sites"]:
                f.lines.append("  {file} | input {original} -> selected {line} | {field} "
                               "| col {column}".format(**site))
                f.lines.append("  " + show(site["excerpt"]))
            f.ask(f"{i:03} {op}", entry["choice"])
    return f


def decision(plan, i, choice):
    op = "keep" if list(plan.groups.values())[i]["kind"] == "TERM" else "replace"
    require(choice in ("", "defer", "reject", op), "DECISIONS")
    site_id = plan.ids[i]
    return dict(site=site_id, choice=choice, binding=fingerprint([site_id, choice]))


def review_state(plan, choices):
    return dict(phase="review", catalog=plan.manifest["catalog"], root=plan.manifest["root"],
                plan=plan.binding, decisions=[decision(plan,i,v) for i,v in enumerate(choices)])


def recover(home):
    desk = home / "private"
    state = load(desk / "state.json")
    cat = Catalog(home)
    require(state["catalog"] == cat.token, "STALE")
    plan = None
    if state["phase"] in ("rules","review"):
        saved = load(desk / "manifest.json")
        root = state["root"]
        require(saved["root"] == root and saved["catalog"] == cat.token
                and saved["selection"]["sessions"] == [cat.items[s] for s in cat.branch(root)],
                "STALE")
        manifest, data, rows = cat.freeze(root)
        require(encode(manifest) == encode(saved), "STALE")
        if state["phase"] == "rules":
            require(state["selection"] == fingerprint(manifest), "STALE")
        else:
            plan = Plan(manifest, data, rows, load(desk / "rules.json"))
            require(state["plan"] == plan.binding and len(state["decisions"]) == len(plan.ids),
                    "STALE")
            rebuilt = review_state(plan, [d["choice"] for d in state["decisions"]])
            require(encode(rebuilt) == encode(state), "DECISIONS")
    else:
        require(state["phase"] in ("choose","confirm"), "STALE")
    return cat,state,plan


def status(state, plan):
    if not plan:
        return {"choose":"CHOOSE","confirm":"CONFIRM","rules":"FILL_RULES"}[state["phase"]],None
    votes = [d["choice"] for d in state["decisions"]]
    pending = sum(v not in ("keep","replace") for v in votes)
    rejected = votes.count("reject")
    counts = dict(plan.stats, available=plan.manifest["available"], pending=pending,
                  rejected=rejected, checked_files=0, checked_lines=0, checked_notes=0)
    return ("REJECTED" if rejected else "PENDING" if pending else "READY"),counts


def current(home):
    cat,state,plan = recover(home)
    form = view(cat,state,plan)
    require(form.render() == read_file(home / "private/worksheet.txt")[0], "UNSAVED")
    return plan,status(state,plan)


def interact(home, action):
    if action == "status":
        return current(home)[1]
    desk = home / "private"
    path, sheet = desk / "state.json", desk / "worksheet.txt"
    if not os.path.lexists(path):
        require(action == "step" and not os.path.lexists(sheet), "NOT_RUN")
        cat = Catalog(home)
        state, plan = dict(phase="choose", catalog=cat.token), None
    else:
        cat,state,plan = recover(home)
        if action == "step":
            answers = view(cat,state,plan).read(sheet)
            if state["phase"] == "choose":
                state.update(phase="confirm", root=cat.select(answers["root"]))
            elif state["phase"] == "confirm":
                if answers["branch"] == "back":
                    state = dict(phase="choose", catalog=cat.token)
                else:
                    require(answers["branch"] == "include", "CONFIRM")
                    manifest,_,_ = cat.freeze(state["root"])
                    save(desk / "manifest.json", encode(manifest))
                    state.update(phase="rules", selection=fingerprint(manifest))
            elif state["phase"] == "rules":
                manifest,data,rows = cat.freeze(state["root"])
                require(encode(manifest) == read_file(desk / "manifest.json")[0], "STALE")
                plan = Plan(manifest, data, rows, answers)
                state = review_state(plan, [""] * len(plan.ids))
                save(desk / "rules.json", encode(answers))
            else:
                state = review_state(plan, list(answers.values()))
    form = view(cat, state, plan)
    save(path, encode(state))
    save(sheet, form.render())
    return status(state, plan)
