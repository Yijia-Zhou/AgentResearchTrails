"""Offline reading aid for the pinned fictional case. All recorded text is inert."""
import json
from html import escape
from release_prep.checks import require
from release_prep.scope import INDEX

STYLE = """
*{box-sizing:border-box}
body{margin:0;background:#f6f3ea;color:#1f3035;font:16px/1.65 system-ui,sans-serif}
main{max-width:890px;margin:auto;padding:36px clamp(15px,5vw,54px) 70px}
header{padding:20px 0 26px;border-top:4px solid #176350}
h1,h2{font-family:Georgia,serif;line-height:1.16;text-wrap:balance}
h1{font-size:clamp(32px,5vw,52px);margin:.35em 0}
h2{font-size:28px;margin:36px 0 12px}
nav,.meta{display:flex;flex-wrap:wrap;gap:6px 18px;align-items:baseline}
nav a,a{color:#075c50;text-underline-offset:4px}a:focus-visible,summary:focus-visible{outline:3px solid #b35424}
.meta,small{font-size:13px;color:#47595d}strong,b,.label{color:#075c50}
.label{font-size:12px;letter-spacing:.12em;text-transform:uppercase;font-weight:700}
article{margin:14px 0;padding:18px 22px;background:#fffefa;border:1px solid #deded4;border-radius:6px}
article:target,details:target,section:target{border-left:5px solid #c46631;background:#fff9e8}
section:target{padding:12px 18px;border-radius:6px}section:target h2{margin-top:0}
article p{font:18px/1.68 Georgia,"Microsoft YaHei",serif;margin:10px 0;white-space:pre-wrap}
aside{background:#e4eee7;border-left:4px solid #20705d;padding:16px 21px;margin:16px 0}
summary{cursor:pointer;color:#135a53;font-size:14px}
details{margin:10px 0}pre{margin:8px 0;font:13px/1.62 ui-monospace,monospace;white-space:pre-wrap}
p,pre,summary,li,article,small{overflow-wrap:anywhere}
.record{background:#f1f4ef;padding:10px}.numbered{padding-left:calc(10px + 4ch);text-indent:-4ch}hr{border:0;border-top:1px solid #b6c6bc;margin:24px 0}
@media(max-width:520px){main{padding-top:16px}article{padding:12px}article p{font-size:17px}}
@media print{article{break-inside:avoid}nav{display:none}}
"""


def reading_page(logs, note, counts, license_text):
    titles = {json.loads(line)["id"]: json.loads(line)["thread_name"]
              for line in logs[INDEX].splitlines()}
    parts = ['''<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'">
<title>Smooth functions · ReleasePrep</title><style>''', STYLE, '''</style>
<main id="top"><header><div class="label">ReleasePrep &nbsp; / &nbsp; Fictional exercise</div>
<h1>Can a smooth function disagree with its Taylor series?</h1>
<p>Follow the conjecture, its withdrawal and two later checks. Times are UTC on 9 April 2026.
The labels are editorial. Expand a source line to see that record in the review copy, with the
replacements already applied.</p>
<nav><a href="#conjecture">Conjecture</a><a href="#withdrawal">Withdrawal</a>
<a href="#estimate">Estimate</a><a href="#example">Counterexample</a>
<a href="#scope">Limits</a></nav></header>''']
    parts.append(f'<aside><b>{counts["selected"]} of {counts["available"]} sessions</b> · '
                 f'{counts["edit_groups"]} replacement decisions changed {counts["edits"]} occurrences. '
                 f'{counts["term_groups"]} decisions kept {counts["terms"]} mathematical uses of Taylor. '
                 'This demonstration replays scripted choices.</aside>')
    anchors = iter([("conjecture","Conjecture"),("withdrawal","Withdrawal"),
                    ("estimate","Decay estimate"),("example","Counterexample")])
    sessions = sorted((json.loads(b.splitlines()[0])["timestamp"],name)
                      for name,b in logs.items() if name != INDEX)
    for rank,(_,name) in enumerate(sessions,1):
        lines = logs[name].decode("utf-8").splitlines()
        meta = json.loads(lines[0])["payload"]
        role = "Parent" if rank == 1 else "Child"
        parts.append(f'<h2>{role} · {escape(titles[meta["id"]])}</h2><small>{escape(name)}</small>')
        for number,line in enumerate(lines,1):
            row = json.loads(line)
            payload = row["payload"]
            kind = payload.get("type")
            if kind == "message":
                body = payload["content"][0]["text"]
                if payload["role"] == "assistant":
                    anchor, heading = next(anchors)
                    title = "Assistant · " + heading
                else:
                    anchor, title = f"question-{rank}-{number}", "User"
            elif kind in ("function_call","function_call_output"):
                anchor, title = f"tool-{rank}-{number}", "Recorded tool " + ("call" if kind=="function_call" else "output")
                body = payload.get("arguments",payload.get("output"))
            else:
                continue
            stamp = escape(row["timestamp"][11:19])
            parts.append(f'<article id="{anchor}"><div class="meta"><b>{title}</b>'
                         f'<a href="#{anchor}">{stamp}</a></div><p>{escape(body)}</p>'
                         f'<details><summary>Source line {number}</summary><pre class="record">'
                         f'{escape(line)}</pre></details></article>')
        parts.append(f'<details><summary>All {len(lines)} records in this session, including mirrors</summary>')
        for i,line in enumerate(lines,1):
            parts.append(f'<pre class="record numbered">{i:2d}  {escape(line)}</pre>')
        parts.append('</details>')
    require(next(anchors, None) is None,"READER")
    parts.append('''<aside><b>Reading guide · English gloss</b><br>
The last child defines f(0) = 0 and f(x) = exp(−1/x²) elsewhere. Every derivative
at zero vanishes, so the Taylor series is zero while the function is positive away from zero.
This is an editorial summary of the Chinese answer.</aside>
<section id="scope"><h2>What does the record establish?</h2>
<p>The parent withdrew its inference before either child session began.
This selection has no later parent message confirming receipt or adoption.
A separate missing discussion is reported by the fictional researcher.</p></section>''')
    parts.append('<details><summary>Selected session index</summary>')
    for i,line in enumerate(logs[INDEX].decode("utf-8").splitlines(),1):
        parts.append(f'<pre class="record numbered">{i:2d}  {escape(line)}</pre>')
    parts.extend(['</details><details><summary>Log review note</summary><pre>',escape(note.decode()),
                  '</pre></details><hr><p>For local review only. This fixed example has no production privacy assessment. '
                  'The reader shows original mathematical notation as text. Recorded commands are data.</p>',
                  '<details><summary>License for this example</summary><pre>',escape(license_text),
                  '</pre></details><a href="#top">Back to the question</a></main></html>'])
    return "\n".join(parts).encode("utf-8")
