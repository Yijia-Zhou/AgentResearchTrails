"""v4 synthetic receipts. No free-form fields and no trust in unvalidated output."""
import json
from release_prep.checks import require, parse, Stop

ACTIONS = ("step", "restore", "status", "build", "check")
FIELDS = set(("selected edges files lines turns questions user_rows answers tools project names "
              "units contacts edits edit_groups terms term_groups available pending rejected "
              "checked_files checked_lines checked_notes").split())
WAIT = {"CHOOSE":"SELECT", "CONFIRM":"CONFIRM", "FILL_RULES":"RULES", "PENDING":"REVIEW",
        "AMBIGUOUS_TITLE":"SELECT", "NO_MATCH":"SELECT", "REJECTED":"REVIEW"}
FAIL = set("RESIDUAL FIDELITY CHANGED GRAPH INDEX MIRROR MEMBER_SET SCOPE_CHANGED DECISIONS "
           "STALE TURN CALL_PAIR ROOT ARGUMENTS".split())
BLOCK = set(("INTERNAL_ERROR PROTOCOL_ERROR NOT_RUN BAD_ARGUMENTS UNSUPPORTED UNSAFE_PATH "
             "UNSUPPORTED_CONTENT LIMIT UNCHECKED RECORD RULES AMBIGUOUS OVERLAP PERMISSION "
             "TERM_SCOPE POLICY FORM_CHANGED UNSAVED OUTPUT_EXISTS NO_COPY BUSY BAD_JSON "
             "DUPLICATE_KEY INVALID_ALIAS LINE_FORMAT ENCODING BAD_STAGE").split())


def receipt(action, reason, counts=None):
    if reason == "VERIFIED":
        rc, state, todo = 0, "VERIFIED", "HUMAN_REVIEW"
    elif reason == "READY":
        rc, state, todo = 0, "READY", "BUILD"
    elif reason in WAIT:
        rc, state, todo = 2, "WAITING", WAIT[reason]
    elif reason in FAIL:
        rc, state, todo = 1, "FAIL", "STOP"
    else:
        rc, state, todo = 2, "UNVERIFIED", "STOP"
        if reason not in BLOCK:
            reason = "INTERNAL_ERROR"
    return rc, dict(schema_version=4, scope="synthetic", action=action, status=state,
                    reason_codes=[] if rc == 0 else [reason], next_step=todo, coverage=counts,
                    formal_log_scan=None, final_zip_scan=None,
                    publication_authorized=False, publication_performed=False)


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)+"\n").encode()


def validate(action, code, out, err):
    def check(value):
        require(value, "PROTOCOL_ERROR")
    try:
        check(action in ACTIONS and type(code) is int and not err and len(out) <= 4096)
        obj = parse(out.decode("ascii"))
        c = obj["coverage"]
        reason = obj["reason_codes"][0] if code else obj["status"]
        check(reason in FAIL | BLOCK | set(WAIT) | {"READY","VERIFIED"})
        rc, exact = receipt(action, reason, c)
        check(code == rc and encode(obj) == encode(exact))
        check(action != "check" or reason not in WAIT)
        check(action == "step" or reason not in ("AMBIGUOUS_TITLE", "NO_MATCH"))
        if reason not in ("VERIFIED", "READY", "PENDING", "REJECTED"):
            check(c is None)
            return obj
        check(set(c) == FIELDS and all(type(n) is int and 0 <= n <= 100000 for n in c.values()))
        check(1 <= c["selected"] <= c["available"] <= 63 and c["files"] == c["selected"]+1
              and c["edges"]+1 == c["selected"] and c["turns"] == c["questions"]
              and c["turns"] >= c["selected"] and c["user_rows"] == 2*c["turns"]
              and c["answers"] >= c["turns"]
              and c["lines"] == 2*c["selected"]+5*c["turns"]+c["answers"]+2*c["tools"])
        keys = [c[k] for k in ("project","names","units","contacts")]
        check(min(keys) > 0 and sum(keys) == c["edits"] <= 4096
              and c["project"] >= c["selected"]+c["turns"]+c["tools"]
              and c["edits"] <= 4*(c["lines"]+c["tools"])
              and 1 <= c["edit_groups"] <= c["edits"] <= 2*c["edit_groups"]
              and 1 <= c["term_groups"] <= c["terms"] <= 2*c["term_groups"]
              and c["rejected"] <= c["pending"] <= c["edit_groups"]+c["term_groups"] <= 256)
        # Each cwd/workdir is a required singleton. Each other rule can hit
        # a field once. Per turn only the question and last answer have mirrors.
        roots = c["selected"] + c["turns"] + c["tools"]
        singles = c["selected"] + c["answers"] - c["turns"] + 2*c["tools"]
        pairs = 2*c["turns"]
        text_hits = [c["project"] - roots, *keys[1:]]
        check(all(n <= singles + 2*pairs for n in text_hits))
        merged = c["edits"] - c["edit_groups"]
        check(sum(max(0, (n - singles + 1)//2) for n in text_hits) <= merged
              <= sum(min(pairs, n//2) for n in text_hits))
        verified = reason == "VERIFIED"
        check((not verified or action in ("build","check"))
              and (reason != "READY" or action in ("status","step","restore"))
              and (c["pending"] > 0) == (reason in ("PENDING","REJECTED"))
              and (c["rejected"] > 0) == (reason == "REJECTED"))
        check([c["checked_files"],c["checked_lines"],c["checked_notes"]] ==
              ([c["files"], c["lines"], 1] if verified else [0,0,0]))
        return obj
    except Exception:
        raise Stop("PROTOCOL_ERROR") from None


def safe(action, operation):
    try:
        reason, counts = operation()
        rc, obj = receipt(action, reason, counts)
        validate(action, rc, encode(obj), b"")
        return rc, obj
    except Stop as exc:
        reasons = set(exc.reasons)
        for reason in ["RESIDUAL","FIDELITY"] + sorted(FAIL) + sorted(BLOCK | set(WAIT)):
            if reason in reasons:
                return receipt(action, reason)
    except (KeyError, IndexError, TypeError, AttributeError, ValueError, UnicodeError):
        return receipt(action, "RECORD")
    except Exception:
        pass
    return receipt(action, "INTERNAL_ERROR")
