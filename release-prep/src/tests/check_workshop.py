"""Run this only in a disposable extraction. No real records, engine or network."""
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import traceback
import uuid
import zipfile
from unittest.mock import patch

PROJECT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(PROJECT),str(PROJECT / "tests")]
from install_workshop import unpack, install, sha
from workshop_driver import Trial, operator, check
from workshop.contract import encode
from workshop.delivery import private_env
from release_prep.scope import INDEX
from practice_host import invoke

BASE = PROJECT.parent
results = []


def passed(label):
    results.append(label)
    print("PASS", label, flush=True)


def read(p):
    return json.loads(p.read_bytes())


def tree(root):
    return {p.relative_to(root).as_posix():p.read_bytes() for p in root.rglob("*") if p.is_file()}


def postcheck(t, archive, counts):
    # The answer key is parsed only after the two independent CLI checks.
    with zipfile.ZipFile(archive) as z:
        e = json.loads(z.read("p2a-workshop/test-only/expected.json"))
    logs = tree(t.target / "logs")
    check({n:dict(bytes=len(raw),sha256=sha(raw)) for n,raw in logs.items()} == e["candidate_members"])
    keys = dict(selected="selected_sessions", turns="turns", answers="assistant_messages",
                questions="user_submissions", user_rows="user_wire_rows", edges="child_links",
                tools="tool_pairs", edits="physical_edits", terms="remaining_mathematical_Taylor_occurrences")
    check(all(counts[k] == e[v] for k,v in keys.items()))
    check(counts["lines"] == e["index_rows"]+e["log_rows"])
    check(dict(zip(("ROOT","AUTHOR","UNIT","CONTACT"),
                   [counts[k] for k in ("project","names","units","contacts")])) == e["edits_by_category"])
    check(counts["available"] == 5 and counts["selected"] == 3 and counts["edit_groups"] == 16
          and counts["term_groups"] == 4 and counts["checked_notes"] == 1)
    mapping = read(t.desk/"manifest.json")["index_map"]
    check([r[:2] for r in mapping] == [[2,1],[4,2],[5,3]])
    note = (t.target/"SCOPE.md").read_text("utf8")
    check("precedes every child" in note and "researcher reports" in note
          and "discussed in the parent" not in note and "no permission" in note)
    passed("postcheck_reference_and_index")


def variation(inbox, original):
    # Test fixture construction, outside the product. Never use expected.json.
    ids = {json.loads(line)["id"]:str(uuid.uuid4()) for line in inbox[INDEX].splitlines()}
    salt = uuid.uuid4().hex[:7]
    hh = random.choice(("06","08","10","16","20"))
    moment = hh+":00:00"
    day = "2030-05-"+str(random.randrange(10,27))
    params = ["/synthetic/desk"+salt,"/release-prep/copy"+salt,
              "Dr "+salt,"Contributor "+salt,"Unit"+salt,"Group "+salt,
              "post"+salt+"@example.invalid","[address omitted]","Method"+salt,"unknown"]
    params[2] = "Dr "+params[8]
    pairs = list(ids.items()) + list(zip(original[::2], params[::2]))
    pairs += [("2026-04-09",day),("2026/04/09",day.replace("-","/")),("T14:","T"+hh+":"),
              ("T14-","T"+hh+"-")]
    def change(s):
        for k,v in pairs:
            s = s.replace(k,v)
        return s
    out = {}
    for name,raw in inbox.items():
        rows = list(map(json.loads,raw.splitlines()))
        if name == INDEX:
            same = rows[0]["thread_name"]
            for row in rows:
                if row["thread_name"] == same:
                    row["thread_name"] = "Research "+salt+" "+original[2]
                else:
                    row["thread_name"] += " "+salt
            random.shuffle(rows)
            if [r["id"] for r in rows] == list(ids):
                rows.reverse()
        else:
            for row in rows:
                p = row["payload"]
                if p.get("type") == "function_call":
                    args = json.loads(p["arguments"])
                    p["arguments"] = json.dumps({k:change(v) for k,v in args.items()},ensure_ascii=False)
        out[change(name)] = b"".join((change(json.dumps(r,ensure_ascii=False))+"\n").encode()
                                    for r in rows)
    return out,params,moment


def begin(prefix, name, data, when="14:00:00", ambiguous=False):
    slot = prefix+"-"+name
    install(data,slot)
    t = Trial(BASE,slot)
    t.choose(when,ambiguous)
    check(len(t.allow)==3 and all(e["first"] == 5 and e["bodies"] == 0
                                 for e in t.log[:-1]))
    return t


def deny(t, expected):
    t.run("build", expected)
    check(not t.target.exists() and not (t.desk/"witness.json").exists())


def tamper(t, path, raw, reason):
    before = path.read_bytes()
    try:
        path.write_bytes(raw)
        deny(t,reason)
    finally:
        path.write_bytes(before)


def substitute(blob, a, b):
    check(a in blob)
    return blob.replace(a,b,1)


def negative_controls(t, values, original):
    state = t.desk/"state.json"
    controls = read(state)
    left,right = controls["decisions"][-2:]
    controls["decisions"][-2:] = [right,left]
    tamper(t,state,encode(controls),"DECISIONS")
    passed("moved_permission")
    rules = read(t.desk/"rules.json")
    rules["name replacement"] += " v2"
    tamper(t,t.desk/"rules.json",encode(rules),"STALE")
    passed("changed_rule")
    manifest = read(t.desk/"manifest.json")
    mapping = manifest["index_map"]
    mapping.reverse()
    tamper(t,t.desk/"manifest.json",encode(manifest),"STALE")
    passed("changed_mapping")
    sessions = manifest["selection"]["sessions"]
    parent = t.home/"inbox"/sessions[0]["file"]
    b = parent.read_bytes()
    term = values[-2].encode()
    tamper(t,parent,b.replace(term,term+b" "+term),"STALE")
    passed("new_occurrence")
    lines = b.splitlines(keepends=True)
    row = json.loads(lines[1])
    row["payload"]["unknown_field"] = "unrecognized"
    tamper(t,parent,lines[0]+encode(row)+b"".join(lines[2:]),"UNSUPPORTED_CONTENT")
    passed("unknown_field")
    tamper(t,parent,b.replace(term,b"data:image/png;base64,AA"),"UNSUPPORTED_CONTENT")
    passed("inline_media")
    child = t.home/"inbox"/sessions[1]["file"]
    other = next(v for k,v in original.items() if k != INDEX and
                 not any(sid in k for sid in t.allow) and
                 json.loads(v.partition(b"\n")[0])["payload"]["source"] != "cli")
    tamper(t, child, other, "GRAPH")
    passed("substituted_child")
    stale = read(state)
    stale["catalog"] = "different-tool-version"
    tamper(t,state,encode(stale),"STALE")
    passed("stale_authority")
    # Alter a disposable tool snapshot only, without touching the source under test.
    with tempfile.TemporaryDirectory(dir=t.evidence) as td:
        base = Path(td)
        new = base/"src"
        shutil.copytree(PROJECT,new)
        shutil.copytree(t.home,base/"exercises"/t.name)
        with (new/"workshop/plan.py").open("ab") as stream:
            stream.write(b"\n# test version\n")
        another = Trial(base,t.name)
        deny(another,"STALE")
        check(another.log[-1]["bodies"] == 0)
    passed("changed_tool_snapshot")


def output_faults(t, values):
    files = read(t.desk/"manifest.json")["selection"]["sessions"]
    root = files[0]["file"]
    clean = tree(t.target)
    logs = {n[5:]:b for n,b in clean.items() if n.startswith("logs/")}
    rows = {n:list(map(json.loads,v.splitlines())) for n,v in logs.items()}

    def test(label, edits, expected):
        folder = t.desk/("stage-"+uuid.uuid4().hex[:12])
        shutil.copytree(t.target,folder)
        for name,raw in edits.items():
            (folder/name).write_bytes(raw)
        # Recompute an untrusted self-report. The verifier has no input for this claim.
        (t.desk/"claimed.json").write_bytes(encode({k:sha(v) for k,v in tree(folder).items()}))
        with tempfile.TemporaryDirectory(dir=t.desk) as td:
            result = subprocess.run([sys.executable,"-I","-B",PROJECT/"workshop/worker.py",
                                     t.name,folder.name], cwd=td, stdin=subprocess.DEVNULL,
                                    capture_output=True,env=private_env(Path(td)),timeout=60)
        from workshop.contract import validate
        obj = validate("check", result.returncode, result.stdout, result.stderr)
        check(result.returncode == 1 and obj["reason_codes"] == [expected])
        passed(label)

    def one(label, predicate, fn, error):
        for n,rs in rows.items():
            if n == INDEX:
                continue
            for i,row in enumerate(rs):
                if predicate(row["payload"]):
                    lines = logs[n].splitlines(keepends=True)
                    lines[i] = fn(lines[i])
                    test(label,{"logs/"+n:b"".join(lines)},error)
                    return
        raise AssertionError("fault not installed")

    for label,typ,key in [("missed_user_mirror","user_message",2),
                          ("missed_completion","task_complete",6),
                          ("missed_argument","function_call",4)]:
        one(label,lambda p:p.get("type")==typ and values[key+1] in json.dumps(p),
            lambda b:substitute(b,values[key+1].encode(),values[key].encode()),"RESIDUAL")
    one("exponent",lambda p:p.get("role")=="assistant" and "e^{-t}" in p["content"][0]["text"],
        lambda b:substitute(b,b"e^{-t}",b"e^{+t}"),"FIDELITY")
    test("conjecture",{"logs/"+root:substitute(logs[root],b"conjecture",b"proved")},"FIDELITY")
    lines = logs[root].splitlines(keepends=True)
    i,j = [n for n,r in enumerate(rows[root]) if r["payload"].get("role")=="assistant"]
    lines[i],lines[j] = lines[j],lines[i]
    test("answer_order",{"logs/"+root:b"".join(lines)},"FIDELITY")
    test("scope_residual",{"SCOPE.md":clean["SCOPE.md"]+values[4].encode()},"RESIDUAL")
    test("scope_claim",{"SCOPE.md":clean["SCOPE.md"]+b"The parent received the result."},
         "SCOPE_CHANGED")
    changed = t.target/"logs"/root
    changed.write_bytes(changed.read_bytes()+b"\n")
    # A copy that cannot be moved stays in place and keeps the original reason.
    from workshop import delivery
    from release_prep.checks import Stop
    with patch.object(Path,"rename",side_effect=PermissionError):
        try:
            delivery.deliver(t.home,"check")
        except Stop as exc:
            check("FIDELITY" in exc.reasons and t.target.exists())
        else:
            check(False)
    t.run("check","FIDELITY")
    check(not t.target.exists() and len(list(t.desk.glob("withdrawn-*"))) == 1)
    passed("changed_after_verification")


def host_faults(t, verified):
    import copy
    for name in ("stderr","bad_json","contradiction","out_of_range","approval","wrong_scope",
                 "pending_success","boolean_count","duplicate_key","bad_total","extra_field"):
        body = copy.deepcopy(verified)
        code, err = 0, b""
        if name=="stderr": err = b"noise"
        if name=="contradiction": code = 1
        if name=="out_of_range": body["coverage"]["selected"] = 500000
        if name=="approval": body["publication_authorized"] = True
        if name=="wrong_scope": body["formal_log_scan"] = {}
        if name=="pending_success": body["coverage"]["pending"] = 1
        if name=="boolean_count": body["coverage"]["tools"] = True
        if name=="bad_total": body["coverage"]["lines"] -= 1
        if name=="extra_field": body["extra"] = "noise"
        raw = encode(body)
        if name=="bad_json": raw = b"{"
        if name=="duplicate_key": raw = b'{"status":"VERIFIED",'+raw[1:]
        fake = subprocess.CompletedProcess([],code,raw,err)
        with patch.object(subprocess,"run",return_value=fake):
            rc,obj = invoke(["check",t.name])
            check(rc==2 and obj["status"]=="UNVERIFIED" and obj["reason_codes"]==["PROTOCOL_ERROR"])
        passed("protocol_"+name)


def rollback_fault(t, lock_witness):
    """Fail readback transiently, so a stale active witness could otherwise pass check."""
    from workshop import delivery
    from release_prep.checks import Stop

    inspect = delivery.inspect
    rename = Path.rename
    locked = {t.target}
    blocked = set()

    def fail_after_move(home, folder, seal=None):
        if folder == t.target:
            check(seal is not None and seal.is_file())
            if lock_witness:
                locked.add(seal)
            raise Stop("CHANGED")
        return inspect(home, folder, seal)

    def locked_rename(self, dst):
        if self in locked:
            blocked.add(self)
            raise PermissionError("locked")
        return rename(self, dst)

    with patch.object(delivery, "inspect", side_effect=fail_after_move), \
         patch.object(Path, "rename", locked_rename):
        try:
            delivery.deliver(t.home, "build")
        except Stop as exc:
            check(exc.reasons == ("CHANGED",))
        else:
            check(False)
    check(blocked == locked and len(blocked) == 1 + int(lock_witness))
    check(t.target.is_dir() and not (t.desk / "witness.json").exists())
    kind = "pending" if lock_witness else "held"
    check(len(list(t.desk.glob(kind + "-witness-*.json"))) == 1)
    # With both locks released, the normal CLI must still refuse this copy.
    check(t.run("check", "NO_COPY")["next_step"] == "STOP")
    t.run("build", "OUTPUT_EXISTS")


def suite(archive,prefix):
    data = unpack(archive)
    settings = operator(archive)
    t = begin(prefix, "main",data,ambiguous=True)
    passed("disambiguation_and_confirmation")
    t.rules(settings)
    votes = t.review(settings[-2])
    check(len(votes)==20)
    t.fill([v if i == 16 else "" for i,v in enumerate(votes)])
    a = t.run("step","PENDING")
    check(a["coverage"]["pending"] == len(votes)-1)
    deny(t,"PENDING")
    passed("first_turn_only")
    t.fill(votes[:-1]+["defer"])
    t.run("step","PENDING")
    deny(t,"PENDING")
    passed("last_term_pending")
    t.fill(votes[:-1]+["reject"])
    t.run("step","REJECTED")
    deny(t,"REJECTED")
    passed("explicit_rejection")
    t.fill(["keep"] + votes[1:])
    t.run("step","DECISIONS")
    deny(t,"UNSAVED")
    passed("keep_cannot_waive")
    t.run("restore","REJECTED")
    t.fill(votes)
    t.run("step","READY")
    t.run("status","READY")
    passed("resume_saved")
    out = t.run("build","VERIFIED")
    check(t.log[-1]["worker"]["violations"] == 0)
    check(t.run("check","VERIFIED",True)["coverage"] == out["coverage"])
    verified = t.run("check","VERIFIED")
    check(tree(t.home/"inbox") == data)
    passed("guarded_build_and_recheck")
    postcheck(t,archive,verified["coverage"])
    t.run("build","OUTPUT_EXISTS")
    passed("no_overwrite")
    host_faults(t,verified)

    bad = begin(prefix,"controls",data)
    bad.fill(settings[:4]+[settings[2]]+settings[5:])
    bad.run("step","AMBIGUOUS")
    passed("duplicate_rule")
    bad.fill(settings[:4]+[settings[2].split()[0]]+settings[5:])
    bad.run("step","OVERLAP")
    passed("overlap")
    for index, value in (
        (3, "{" + settings[3] + "}"),
        (5, settings[4].replace("_", r"\u005f", 1)),
        (5, "".join("%%%02x" % b for b in settings[4].encode())),
        (5, "data:image/png;base64,AA"),
    ):
        attempt = list(settings)
        attempt[index] = value
        bad.fill(attempt)
        bad.run("step", "RULES")
    passed("early_invalid_replacements")
    bad.rules(settings)
    bad.fill(bad.review(settings[-2]))
    bad.run("step","READY")
    negative_controls(bad, settings, data)
    bad.run("build","VERIFIED")
    output_faults(bad,settings)

    # This branch has a different project, identities, ordering and terms.
    alt,values,stamp = variation(data,settings)
    other = begin(prefix,"variant",alt,when=stamp,ambiguous=True)
    other.rules(values)
    before = read(other.desk/"state.json")
    before["decisions"] = read(t.desk/"state.json")["decisions"]
    tamper(other,other.desk/"state.json",encode(before),"DECISIONS")
    passed("old_votes_new_branch")
    other.fill(other.review(values[-2]))
    other.run("step","READY")
    other.run("build","VERIFIED")
    other.run("check","VERIFIED")
    check(tree(other.home/"inbox")==alt)
    passed("randomized_case")

    # Unselected bodies are intentionally unparseable, with a forbidden literal.
    poison = {n:(v if n==INDEX or any(sid in n for sid in t.allow) else
                 v.partition(b"\n")[0]+b"\n\xff"+settings[2].encode()+b"\n") for n,v in data.items()}
    p = begin(prefix,"fence",poison)
    p.rules(settings)
    p.fill(p.review(settings[-2]))
    p.run("step","READY")
    p.run("build","VERIFIED")
    p.run("check","VERIFIED")
    check(tree(t.target) == tree(p.target))
    passed("excluded_poison_and_byte_fence")

    # A hard literal in a supported but non-editable field must outrank pending review.
    contaminated = dict(data)
    key = next(k for k in data if t.allow[0] in k)
    lines = data[key].splitlines(keepends=True)
    context = json.loads(lines[2])
    context["payload"]["model"] = settings[4]
    lines[2] = encode(context)
    contaminated[key] = b"".join(lines)
    a = begin(prefix,"hard",contaminated)
    a.rules(settings)
    deny(a,"RESIDUAL")
    passed("residual_before_pending")
    a.fill(a.review(settings[-2]))
    a.run("step","READY")
    deny(a,"RESIDUAL")
    passed("hard_residual_after_all_decisions")

    # A rejected draft may remain private, but must never be renamed for delivery.
    from workshop import delivery
    from release_prep.checks import Stop
    fresh = begin(prefix,"abort",data)
    fresh.rules(settings)
    fresh.fill(fresh.review(settings[-2]))
    fresh.run("step","READY")
    with patch.object(delivery,"child",return_value=(2,{"reason_codes":["PROTOCOL_ERROR"]})):
        try:
            delivery.deliver(fresh.home,"build")
        except Stop as exc:
            check(exc.reasons == ("PROTOCOL_ERROR",))
        else:
            check(False)
    check(not fresh.target.exists() and not (fresh.desk/"witness.json").exists())
    passed("draft_blocked_on_worker_failure")

    # If the final rename fails, the checked copy must still be withdrawn.
    active = fresh.desk / "witness.json"
    rename = Path.rename
    def block_activation(self, dst):
        if dst == active:
            check(fresh.target.is_dir() and not active.exists())
            check(readback.call_args.args == (fresh.home, fresh.target, self))
            raise PermissionError("activation blocked")
        return rename(self, dst)

    with patch.object(delivery, "inspect", wraps=delivery.inspect) as readback, \
         patch.object(Path, "rename", block_activation):
        try:
            delivery.deliver(fresh.home, "build")
        except PermissionError as exc:
            check(str(exc) == "activation blocked")
        else:
            check(False)
    check(not fresh.target.exists() and not active.exists())
    fresh.run("check", "NO_COPY")
    passed("witness_activation_failure_withdraws_copy")

    rollback_fault(fresh, lock_witness=False)
    passed("build_rollback_preserves_reason")

    both = begin(prefix, "both-locked", data)
    both.rules(settings)
    both.fill(both.review(settings[-2]))
    both.run("step", "READY")
    rollback_fault(both, lock_witness=True)
    passed("double_rollback_failure_never_activates_witness")

    from workshop import desk
    before_entries = set(fresh.desk.iterdir())
    with patch.object(Path, "replace", side_effect=PermissionError("locked")):
        try:
            desk.save(fresh.sheet, b"blocked\n")
        except PermissionError:
            pass
        else:
            check(False)
    check(set(fresh.desk.iterdir()) == before_entries)
    passed("save_cleans_temp_on_replace_error")


if __name__=="__main__":
    try:
        check(len(sys.argv)==3)
        suite(Path(sys.argv[1]),sys.argv[2])
        print("TOTAL",len(results),"PASS")
    except Exception as exc:
        print("FAILED",len(results),type(exc).__name__,
              [e.lineno for e in traceback.extract_tb(exc.__traceback__)])
        sys.exit(1)
