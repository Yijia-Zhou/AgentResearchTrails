"""Codex subset used by the synthetic manifest format."""
import re
from .checks import Stop, require, parse
from .scope import INDEX

USER = "/payload/content/0/text"


# Only fields in the synthetic text contract can enter a successful result.
# Keep these source-specific checks separate from the marker scanner.
_ENVELOPE = frozenset(("timestamp", "ordinal", "type", "payload"))
_META = frozenset(("id", "cwd", "originator", "cli_version", "model_provider", "source"))
_CHILD = frozenset(("thread_source", "parent_thread_id", "agent_nickname", "agent_path"))
_PAYLOADS = {
    ("event_msg", "task_started"): ("type", "turn_id", "root_turn_id"),
    ("turn_context", None): ("turn_id", "root_turn_id", "cwd", "model"),
    ("response_item", "message"): ("type", "role", "content"),
    ("event_msg", "user_message"): ("type", "message"),
    ("response_item", "function_call"): ("type", "name", "arguments", "call_id"),
    ("response_item", "function_call_output"): ("type", "call_id", "output"),
    ("event_msg", "task_complete"): ("type", "turn_id", "last_agent_message"),
}


def text_fields(obj, allowed, structured=()):
    require(type(obj) is dict and obj.keys() <= set(allowed), "UNSUPPORTED_CONTENT")
    for key, val in obj.items():
        if key not in structured:
            require(type(val) is str, "UNSUPPORTED_CONTENT")
            if key in ("turn_id", "root_turn_id", "call_id"):
                require(val.strip(), "UNSUPPORTED_CONTENT")


def text_subset(rows):
    """Check both original and candidate records. Do not silently discard added fields."""
    for item in rows[INDEX]:
        text_fields(item, ("id", "thread_name", "updated_at"))
    for name, log in rows.items():
        if name == INDEX:
            continue
        for r in log:
            text_fields(r, _ENVELOPE, ("ordinal", "payload"))
            p = r["payload"]
            if r["type"] == "session_meta":
                if p["source"] == "cli":
                    text_fields(p, _META)
                else:
                    text_fields(p, _META | _CHILD, ("source",))
                    origin = p["source"]
                    text_fields(origin, ("subagent",), ("subagent",))
                    sub = origin["subagent"]
                    text_fields(sub, ("thread_spawn",), ("thread_spawn",))
                    spawn = sub["thread_spawn"]
                    text_fields(spawn, ("parent_thread_id", "depth", "agent_nickname"), ("depth",))
                    if "depth" in spawn:
                        require(type(spawn["depth"]) is int and spawn["depth"] > 0, "UNSUPPORTED_CONTENT")
                continue
            kind = (r["type"], p.get("type"))
            require(kind in _PAYLOADS, "UNSUPPORTED_CONTENT")
            text_fields(p, _PAYLOADS[kind], ("content",))
            if kind == ("response_item", "message"):
                require(type(p["content"]) is list, "UNSUPPORTED_CONTENT")
                for part in p["content"]:
                    text_fields(part, ("type", "text"))


def graph(sel):
    sessions = {}
    for s in sel["sessions"]:
        require(
            set(s) == {"id", "file", "parent_id"}
            and re.fullmatch(r"[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12}", s["id"])
            and s["file"].startswith("sessions/")
            and s["file"].endswith("-" + s["id"] + ".jsonl")
            and s["id"] not in sessions,
            "GRAPH",
        )
        sessions[s["id"]] = s
    require(
        len(sessions) + 1 == len(sel["files"])
        and {s["file"] for s in sessions.values()} | {INDEX} == {f["file"] for f in sel["files"]},
        "GRAPH",
    )
    for sid in sessions:
        chain = set()
        while sid is not None:
            require(sid in sessions and sid not in chain, "GRAPH")
            chain.add(sid)
            sid = sessions[sid]["parent_id"]
    return sessions


def wire_rows(raw):
    require(raw.endswith(b"\n") and b"\r" not in raw, "LINE_FORMAT")
    for line in raw[:-1].split(b"\n"):
        require(0 < len(line) <= 262144, "LIMIT")
        try:
            obj = parse(line.decode("utf8"))
        except UnicodeError:
            raise Stop("ENCODING") from None
        require(type(obj) is dict, "RECORD")
        yield obj


def view(data):
    return {n: list(wire_rows(b)) for n, b in data.items()}


def message(p, role):
    require(
        p["type"] == "message"
        and p["role"] == role
        and len(p["content"]) == 1
        and p["content"][0]["type"] == ("input_text" if role == "user" else "output_text"),
        "MIRROR",
    )
    return p["content"][0]["text"]


def topology(sel, rows, root):
    try:
        return inspect(sel, rows, root)
    except (KeyError, ValueError, TypeError, AttributeError, IndexError):
        raise Stop("RECORD") from None


def inspect(sel, rows, root):
    sessions = graph(sel)
    ids = tuple(x["id"] for x in rows[INDEX])
    require(
        len(ids) == len(sessions)
        and set(ids) == set(sessions)
        and all(
            isinstance(i["thread_name"], str) and i["thread_name"].strip() for i in rows[INDEX]
        ),
        "INDEX",
    )
    result = [ids]
    for sid, s in sessions.items():
        log = rows[s["file"]]
        m = log[0]["payload"]
        require(log[0]["type"] == "session_meta" and m["id"] == sid, "GRAPH")
        require(m["cwd"] == root, "ROOT")
        parent = s["parent_id"]
        if parent is None:
            require(
                m["source"] == "cli" and not ({"thread_source", "parent_thread_id"} & m.keys()),
                "GRAPH",
            )
        else:
            spawn = m["source"]["subagent"]["thread_spawn"]
            require(
                m["thread_source"] == "subagent"
                and m["parent_thread_id"] == parent == spawn["parent_thread_id"],
                "GRAPH",
            )
        state = "start"
        turns = set()
        calls = set()
        active = None
        for i, r in enumerate(log):
            p = r["payload"]
            require(
                type(r["ordinal"]) is int
                and r["ordinal"] == i
                and type(r["timestamp"]) is str
                and "forked_from_id" not in r
                and "forked_from_id" not in p,
                "RECORD",
            )
            if not i:
                continue
            kind = r["type"], p.get("type")
            result.append(
                (
                    sid,
                    parent,
                    r["ordinal"],
                    r["timestamp"],
                    kind,
                    p.get("role"),
                    p.get("turn_id"),
                    p.get("call_id"),
                    p.get("root_turn_id"),
                )
            )
            if state == "start":
                require(
                    kind == ("event_msg", "task_started")
                    and p["turn_id"] not in turns
                    and bool(p["turn_id"]),
                    "TURN",
                )
                turn = p["turn_id"]
                turns.add(turn)
                turn_root = p["root_turn_id"]
                state = "context"
            elif state == "context":
                require(
                    r["type"] == "turn_context"
                    and p["turn_id"] == turn
                    and p["root_turn_id"] == turn_root,
                    "TURN",
                )
                require(p["cwd"] == root, "ROOT")
                state = "question"
            elif state == "question":
                require(r["type"] == "response_item", "MIRROR")
                question = message(p, "user")
                state = "mirror"
            elif state == "mirror":
                require(
                    kind == ("event_msg", "user_message")
                    and p["message"] == question
                    and question,
                    "MIRROR",
                )
                last = None
                state = "answer"
            elif active is not None:
                require(
                    kind == ("response_item", "function_call_output")
                    and p["call_id"] == active
                    and isinstance(p["output"], str),
                    "CALL_PAIR",
                )
                active = None
            elif kind == ("response_item", "function_call"):
                require(
                    p["name"] == "exec_command"
                    and isinstance(p["arguments"], str)
                    and p["call_id"] not in calls
                    and bool(p["call_id"]),
                    "CALL_PAIR",
                )
                args = parse(p["arguments"])
                require(
                    set(args) == {"cmd", "workdir"}
                    and type(args["cmd"]) is str
                    and args["workdir"] == root,
                    "ARGUMENTS",
                )
                active = p["call_id"]
                calls.add(active)
            elif kind == ("response_item", "message"):
                last = message(p, "assistant")
            else:
                require(kind == ("event_msg", "task_complete") and p["turn_id"] == turn, "TURN")
                require(last and p["last_agent_message"] == last, "MIRROR")
                state = "start"
        require(state == "start" and turns and active is None, "TURN")
    text_subset(rows)
    return result


def permit(name, row, ptr, inner, rule):
    if name == INDEX:
        valid = ptr == "/thread_name" and inner is None
    else:
        p = row["payload"]
        kind = (row["type"], p.get("type"))
        if kind == ("response_item", "function_call"):
            valid = ptr == "/payload/arguments" and inner in ("/workdir", "/cmd")
        else:
            valid = inner is None and ptr == {
                ("session_meta", None): "/payload/cwd",
                ("turn_context", None): "/payload/cwd",
                ("response_item", "message"): USER,
                ("event_msg", "user_message"): "/payload/message",
                ("event_msg", "task_complete"): "/payload/last_agent_message",
                ("response_item", "function_call_output"): "/payload/output",
            }.get(kind)
    require(
        valid
        and isinstance(ptr, str)
        and (rule == "ROOT") == (ptr == "/payload/cwd" or inner == "/workdir"),
        "PERMISSION",
    )


def overlay(value, rows, approved):
    from .checks import digest

    try:
        require(
            set(value) == {"test_only", "scope", "target", "translation_zh", "note_en"}
            and value["test_only"] is True
            and value["scope"] == "synthetic"
            and all(
                type(value[k]) is str and value[k].strip() for k in ("translation_zh", "note_en")
            ),
            "OVERLAY",
        )
        t = value["target"]
        require(
            set(t) == {"file", "line", "pointer", "candidate_text_sha256"}
            and t["pointer"] == USER
            and type(t["line"]) is int
            and t["line"] > 0,
            "OVERLAY_TARGET",
        )
        i = t["line"] - 1
        log = rows[t["file"]]
        # The owner supplies the permitted occurrence independently of the overlay.
        require(
            i >= 3 and log[i]["type"] == "response_item" and log[i - 1]["type"] == "turn_context",
            "OVERLAY_TARGET",
        )
        occurrence = (
            t["file"],
            log[0]["payload"]["id"],
            log[i - 1]["payload"]["turn_id"],
            t["line"],
            t["line"] + 1,
            log[i]["payload"]["role"],
            t["pointer"],
        )
        require(occurrence == approved, "OVERLAY_TARGET")
        text = message(log[i]["payload"], "user")
        require(
            log[i + 1]["payload"]["type"] == "user_message"
            and text == log[i + 1]["payload"]["message"],
            "OVERLAY_TARGET",
        )
        require(digest(text.encode()) == t["candidate_text_sha256"], "OVERLAY_DIGEST")
    except (KeyError, TypeError, IndexError, AttributeError):
        raise Stop("OVERLAY_TARGET") from None
