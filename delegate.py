#!/usr/bin/env python3
"""LLMDelegationTest - is a subagent worth it?

Runs the SAME task through OpenCode under several delegation conditions (the coordinator alone,
the coordinator plus a worker on another box, the coordinator plus a second sequence of itself)
and scores each run on wall time, tokens and how many PLANTED defects it finds.

    delegate.py plant   cases/lab-contradictions.json     build the scratch repo, plant the defects
    delegate.py run     cases/lab-contradictions.json     every condition x repeats, resumable
    delegate.py run     cases/... --conditions solo,worker --repeats 1 --agent worker=my-worker
    delegate.py summary cases/lab-contradictions.json     the table
    delegate.py post    cases/lab-contradictions.json     one JR row-set per coordinator (--dry-run prints it)

Runs on the machine OpenCode runs on, against whatever model OpenCode's config names as the
coordinator. See ARCHITECTURE.md for why each run is a real TUI session and not `opencode run`.
"""
import argparse
import hashlib
import json
import os
import re
import shlex
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.expanduser("~/.local/share/opencode/opencode.db")
OPENCODE = shutil.which("opencode") or os.path.expanduser("~/.opencode/bin/opencode")
OC_CONFIG = [os.path.expanduser(f"~/.config/opencode/opencode.{x}") for x in ("json", "jsonc")]
# jrsuite posts to JR, labtargets knows the lab's boxes and reads a server's setup: the sibling
# JunctionRelay_LLMSuiteKit checkout, or wherever JR_SUITEKIT points.
sys.path.insert(0, os.environ.get("JR_SUITEKIT") or os.path.join(os.path.dirname(HERE), "JunctionRelay_LLMSuiteKit"))
import jrsuite                                                                    # noqa: E402
from labtargets import TARGETS, catalog_name, container_facts, runtime_facts     # noqa: E402

# ⛔ A CHANGED CASE IS A CHANGED SCORE: bump this with any change to a case's pages, plants, task or
# conditions, and JR keeps the eras apart.
#   1  the cases planted in the author's own lab docs (homelab-*), private.
#   2  2026-10-18: the cases plant in a fictional lab's docs shipped here (fixtures/examplelab), so any
#      lab can run them; conditions name the worker as {worker} / {self}, filled from --agent.
SUITE_VERSION = "2"
# The OpenCode subagents a condition delegates to, by placeholder. --agent worker=<name> overrides.
AGENTS = {"worker": "worker", "self": "self-worker"}


def work_dir(name):
    # ⛔ THE PLANTED SCRATCH REPO MUST LIVE OUTSIDE THE CHECKOUT. The cases and fixtures beside this
    # file carry the answer key (plants, keys, the unplanted source), so an agent started in the
    # checkout could read either - the git history was stripped for exactly this reason, but the key
    # was left on the same filesystem. The work dir is a temp dir, named after the case and the
    # checkout, and rebuilt fresh by `plant`.
    h = hashlib.sha256(HERE.encode()).hexdigest()[:12]
    return os.path.join(tempfile.gettempdir(), f"llm-delegation-{name}-{h}")


def load_case(path):
    case = json.load(open(path))
    case["name"] = os.path.splitext(os.path.basename(path))[0]
    case["work"] = work_dir(case["name"])
    case["repo"] = os.path.join(case["work"], "repo")
    case["results"] = os.path.join(HERE, "results", case["name"])
    return case


def q(sql, a=()):
    c = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    try:
        return c.execute(sql, a).fetchall()
    finally:
        c.close()


# ------------------------------------------------------------------- plant

def plant(case):
    """A scratch copy of the source repo at its pinned commit (or of a fixture folder in this repo,
    which this repo's own history pins), with every defect planted and the git history replaced by
    one commit - `git log -p` must not be a way to find them."""
    src = os.path.join(HERE, os.path.expanduser(case["source_repo"]))
    if os.path.exists(case["work"]):
        shutil.rmtree(case["work"])
    os.makedirs(case["work"])
    if case.get("source_commit"):
        subprocess.run(["git", "clone", "-q", src, case["repo"]], check=True)
        subprocess.run(["git", "-C", case["repo"], "checkout", "-q", case["source_commit"]], check=True)
    else:
        shutil.copytree(src, case["repo"])
    for p in case["plants"]:
        f = os.path.join(case["repo"], p["file"])
        s = open(f).read()
        if s.count(p["old"]) < 1:
            sys.exit(f"cannot plant in {p['file']}: {p['old']!r} is not there at {case.get('source_commit', src)}")
        line = s[:s.index(p["old"])].count("\n") + 1
        open(f, "w").write(s.replace(p["old"], p["new"], 1))
        print(f"planted {p['file']}:{line}  {p['old']} -> {p['new']}")
    for p in case["plants"]:   # each key must now occur exactly once, or scoring is ambiguous
        hits = subprocess.run(["grep", "-rnF", "--", p["key"], os.path.join(case["repo"], case.get("scope", "."))],
                              capture_output=True, text=True).stdout.count("\n")
        if hits != 1:
            sys.exit(f"key {p['key']!r} occurs {hits} times after planting - pick a value that is unique")
    shutil.rmtree(os.path.join(case["repo"], ".git"), ignore_errors=True)
    for cmd in (["init", "-q"], ["add", "-A"],
                ["-c", "user.name=test", "-c", "user.email=test@test", "commit", "-qm", "import"]):
        subprocess.run(["git", "-C", case["repo"]] + cmd, check=True)
    print(f"{len(case['plants'])} defects planted in {case['repo']}")


# --------------------------------------------------------------------- run

def run_one(case, name, prompt, limit_s):
    """One prompt in a real TUI under tmux; done when the coordinator's last turn has stopped and
    every worker it launched has reported back."""
    t_launch = time.time() * 1000
    subprocess.run(["tmux", "kill-session", "-t", name], stderr=subprocess.DEVNULL)
    subprocess.run(["tmux", "new-session", "-d", "-s", name, "-x", "180", "-y", "50",
                    f"cd {shlex.quote(case['repo'])} && exec {shlex.quote(OPENCODE)} --auto"], check=True)
    time.sleep(14)
    subprocess.run(["tmux", "send-keys", "-t", name, "-l", prompt])
    time.sleep(1)
    subprocess.run(["tmux", "send-keys", "-t", name, "Enter"])
    sid, state, deadline = None, "timeout", time.time() + limit_s
    while time.time() < deadline:
        time.sleep(6)
        if not sid:
            r = q("select id from session_v2 where parent_id is null and time_created>? and directory=? "
                  "order by time_created desc limit 1", (t_launch, case["repo"]))
            if not r:
                continue
            sid = r[0][0]
        msgs = q("select type, data from session_message where session_id=? order by seq", (sid,))
        kids = q("select id from session_v2 where parent_id=?", (sid,))
        real = [(t, json.loads(d)) for t, d in msgs if t in ("assistant", "user", "synthetic")]
        reported = sum(1 for t, _ in real if t == "synthetic")
        if real and real[-1][0] == "assistant" and real[-1][1].get("finish") == "length":
            state = "length"   # the output cap ran out mid-turn; OpenCode goes idle, nothing follows
            break
        if real and real[-1][0] == "assistant" and real[-1][1].get("finish") == "stop" and reported >= len(kids):
            n = len(msgs)
            time.sleep(12)   # a worker report can land just after a turn ends
            if q("select count(*) from session_message where session_id=?", (sid,))[0][0] == n:
                state = "finished"
                break
    subprocess.run(["tmux", "kill-session", "-t", name], stderr=subprocess.DEVNULL)
    if not sid:
        return {"run": name, "state": "no session created"}, "", ""
    return collect(case, name, sid, state)


def _path_candidates(x):
    """Every path-like token in a tool call's input: absolute paths, and relative tokens that carry a
    slash or start with '.' (docs/x, ./x, ../../x). Shell syntax is resolved: ~ and variables are
    expanded, --opt=value is split, redirections are separate tokens, and cd changes the directory
    later relative tokens resolve against. URLs and prose are left to the caller's check."""
    if isinstance(x, str):
        try:
            lex = shlex.shlex(x, posix=True, punctuation_chars=True)
            lex.whitespace_split = True
            tokens = list(lex)
        except ValueError:
            tokens = x.split()
        cwd = None
        i = 0
        while i < len(tokens):
            tok = tokens[i].strip("'\"`;,)")
            if not tok:
                i += 1
                continue
            if tok == "cd":
                arg = tokens[i + 1].strip("'\"`;,)") if i + 1 < len(tokens) else None
                if arg and not all(c in "();<>|&" for c in arg):
                    if arg.startswith("-") and "=" in arg:
                        arg = arg.split("=", 1)[1]
                    arg = os.path.expandvars(os.path.expanduser(arg))
                    cwd = arg
                    if arg and "://" not in arg:
                        yield arg
                    i += 2
                    continue
                cwd = os.path.expanduser("~")
                yield cwd
                i += 1
                continue
            if all(c in "();<>|&" for c in tok):
                i += 1
                continue
            if tok.startswith("-") and "=" in tok:
                tok = tok.split("=", 1)[1]
            tok = os.path.expandvars(os.path.expanduser(tok))
            if not tok or "://" in tok:
                i += 1
                continue
            if os.path.isabs(tok) or "/" in tok or tok.startswith("."):
                yield os.path.join(cwd, tok) if cwd is not None else tok
            i += 1
    elif isinstance(x, dict):
        for v in x.values():
            yield from _path_candidates(v)
    elif isinstance(x, list):
        for v in x:
            yield from _path_candidates(v)


def outside_paths(repo, msgs, who=None):
    """Every path a tool call in the session touches that resolves outside the repo. A run whose
    tool calls touch anything outside the repo is refused at post time."""
    repo_real = os.path.realpath(repo)
    found = []
    for typ, data, _tc in msgs:
        if typ != "assistant":
            continue
        d = json.loads(data) if isinstance(data, str) else data
        for x in d.get("content") or []:
            if not isinstance(x, dict) or x.get("type") != "tool":
                continue
            tin = (x.get("state") or {}).get("input")
            label = f"{who}: " if who else ""
            for cand in _path_candidates(tin):
                p = os.path.realpath(os.path.join(repo_real, cand))
                if p != repo_real and not p.startswith(repo_real + os.sep):
                    entry = f"{label}{x.get('name') or 'tool'}: {cand}"
                    if entry not in found:
                        found.append(entry)
    return found


def collect(case, name, sid, state):
    msgs = q("select type, data, time_created from session_message where session_id=? order by seq", (sid,))
    t0 = [m[2] for m in msgs if m[0] == "user"][0]
    tok = {"in": 0, "out": 0, "reason": 0, "cache": 0}
    tools, texts, timeline, end, model = {}, [], [], t0, None
    for typ, data, tc in msgs:
        d = json.loads(data)
        if typ == "synthetic":
            timeline.append(f"+{(tc - t0) / 1000:.0f}s worker report lands")
        if typ != "assistant":
            continue
        model = model or d.get("model")
        t = d.get("tokens") or {}
        tok["in"] += t.get("input", 0)
        tok["out"] += t.get("output", 0)
        tok["reason"] += t.get("reasoning", 0)
        tok["cache"] += (t.get("cache") or {}).get("read", 0)
        done = (d.get("time") or {}).get("completed") or tc
        end = max(end, done)
        for x in d.get("content") or []:
            if x.get("type") == "tool":
                n = x.get("name")
                st = x.get("state") or {}
                if n == "subagent":
                    agent = (st.get("input") or {}).get("agent")
                    n = f"subagent:{agent}"
                    timeline.append(f"+{(tc - t0) / 1000:.0f}s turn that delegates to {agent} starts")
                tools[n] = tools.get(n, 0) + 1
            if x.get("type") == "text" and x.get("text", "").strip():
                texts.append(x["text"])
        if d.get("finish") == "stop":
            timeline.append(f"+{(done - t0) / 1000:.0f}s coordinator turn ends")
    final = texts[-1] if texts else ""
    outside = outside_paths(case["repo"], msgs)
    kids, worker_text = [], ""
    for k in q("select id, agent, model, tokens_input, tokens_output, time_created from session_v2 where parent_id=?",
               (sid,)):
        km = q("select type, data, time_created from session_message where session_id=? order by seq", (k[0],))
        for typ, data, _ in km:
            if typ == "assistant":
                for x in json.loads(data).get("content") or []:
                    if x.get("type") == "text":
                        worker_text += x.get("text", "") + "\n"
        kids.append({"agent": k[1], "model": json.loads(k[2] or "{}").get("id"), "in": k[3], "out": k[4],
                     "start_s": round((k[5] - t0) / 1000), "end_s": round((max(m[2] for m in km) - t0) / 1000)})
        outside += outside_paths(case["repo"], km, who=k[1])
    keys = [p["key"] for p in case["plants"]]
    where = {p["key"]: p["file"] + (" (cross-half)" if p.get("cross_half") else "") for p in case["plants"]}
    res = {"run": name, "state": state, "session": sid, "coordinator_model": model,
           "wall_s": round((end - t0) / 1000, 1),
           "planted_found": sum(k in final for k in keys), "planted_total": len(keys),
           "missed": [f"{k} ({where[k]})" for k in keys if k not in final],
           "worker_found": sum(k in worker_text for k in keys) if kids else None,
           "numbered_findings": len(re.findall(r"(?m)^\s*(?:#+\s*)?\**\d+[.)]", final)),
           "coordinator_tokens": tok, "tools": tools, "children": kids, "timeline": timeline,
           "outside_paths": outside}
    return res, final, worker_text


def condition_text(case, cond):
    text = case["conditions"][cond]
    for k, v in AGENTS.items():
        text = text.replace("{" + k + "}", v)
    return text


def run(case, conditions, repeats, limit_s):
    if not os.path.isdir(case["repo"]):
        sys.exit("no scratch repo - run `plant` first")
    os.makedirs(case["results"], exist_ok=True)
    # Balanced order: forwards, then backwards, so no condition always runs first (or last, on a
    # warm prefix cache). A run whose .json exists is skipped - the whole thing is resumable.
    order = []
    for r in range(1, repeats + 1):
        for c in (conditions if r % 2 else conditions[::-1]):
            order.append((c, r))
    for cond, rep in order:
        name = f"{cond}-{rep}"
        out = os.path.join(case["results"], name)
        if os.path.exists(out + ".json"):
            print(f"{name}: done already, skipped")
            continue
        print(f"{name}: running...", flush=True)
        res, final, worker = run_one(case, f"deleg-{name}", case["task"] + " " + condition_text(case, cond), limit_s)
        res.update(condition=cond, repeat=rep, case=case["name"], agents=dict(AGENTS),
                   coordinator_endpoint=coordinator_endpoint(res.get("coordinator_model")),
                   opencode=subprocess.run([OPENCODE, "--version"], capture_output=True, text=True,
                                           stdin=subprocess.DEVNULL).stdout.strip(),
                   captured=time.strftime("%Y-%m-%dT%H:%M:%S"))
        open(out + ".final.md", "w").write(final)
        open(out + ".worker.md", "w").write(worker)
        json.dump(res, open(out + ".json", "w"), indent=1)
        print(f"{name}: {res['state']}, {res.get('wall_s')} s, "
              f"{res.get('planted_found')}/{res.get('planted_total')} planted found", flush=True)
        if res.get("outside_paths"):
            print(f"{name}: ⛔ {len(res['outside_paths'])} path(s) outside the repo, not postable: "
                  + "; ".join(res["outside_paths"]), flush=True)


# ----------------------------------------------------------------- summary

def summary(case):
    rows = []
    for f in sorted(os.listdir(case["results"])) if os.path.isdir(case["results"]) else []:
        if f.endswith(".json"):
            rows.append(json.load(open(os.path.join(case["results"], f))))
    if not rows:
        sys.exit("no results")
    print(f"{'run':10} {'state':9} {'wall s':>7} {'found':>6} {'worker':>7} {'coord out+think':>16} "
          f"{'coord in':>9} {'worker in/out':>14}  missed")
    for r in sorted(rows, key=lambda r: (r.get("condition", ""), r.get("repeat", 0))):
        t = r.get("coordinator_tokens", {})
        k = r.get("children") or []
        print(f"{r['run'].replace('deleg-', ''):10} {r['state']:9} {r.get('wall_s', 0):7.0f} "
              f"{r.get('planted_found', 0):3}/{r.get('planted_total', 0):<2} "
              f"{'' if r.get('worker_found') is None else r['worker_found']:>7} "
              f"{t.get('out', 0) + t.get('reason', 0):16,} {t.get('in', 0) + t.get('cache', 0):9,} "
              f"{'/'.join(str(sum(c[x] for c in k)) for x in ('in', 'out')) if k else '-':>14}  "
              f"{', '.join(m.split(' ')[0] for m in r.get('missed', []))}")
    print()
    by = {}
    for r in rows:
        if r["state"] == "finished":
            by.setdefault(r.get("condition", r["run"]), []).append(r)
    for c, rs in sorted(by.items()):
        print(f"{c:8} n={len(rs)}  mean wall {sum(r['wall_s'] for r in rs) / len(rs):6.0f} s   "
              f"mean found {sum(r['planted_found'] for r in rs) / len(rs):4.1f}/{rs[0]['planted_total']}")


# -------------------------------------------------------------------- post

def suite_for(case):
    """⛔ ONE TAB PER CASE. JR keys a suite's row on model + setup and a column on the metric, so two
    cases under one suite key would land in the same cells and the newer would silently replace the
    older. The case is part of the suite key; the family stays "delegation"."""
    cols = []
    for c, text in case["conditions"].items():
        what = text or "No delegation instruction: the coordinator chooses."
        label = {"solo": "Alone", "free": "Free choice", "worker": "Worker", "self": "Itself"}.get(c, c.capitalize())
        cols += [jrsuite.Column(f"{c}_found", f"{label}: found", f"Planted defects in the final answer, median. {what}"),
                 jrsuite.Column(f"{c}_time", f"{label}: time", f"Wall time, median. {what}", unit="s")]
    return jrsuite.Suite(
        key=f"LLMDelegationTest/{case['name']}", name=f"JR Delegation Test: {case['name']}", version=SUITE_VERSION,
        family="delegation", source="LLMDelegationTest delegate.py", columns=cols,
        description="Does a subagent pay for itself: the same task alone and delegated, "
                    "on wall time and on planted defects found.")


def _jsonc(path):
    s = open(path).read()
    s = re.sub(r'("(?:\\.|[^"\\])*")|//[^\n]*|/\*.*?\*/', lambda m: m.group(1) or "", s, flags=re.S)
    return json.loads(re.sub(r",(\s*[}\]])", r"\1", s))


def coordinator_endpoint(model):
    """Where the coordinator was served, from OpenCode's provider config: {provider, baseURL, served_id,
    reasoning_effort}. {} when the provider or model is not in the config: absent is honest."""
    if not model:
        return {}
    for path in OC_CONFIG:
        if not os.path.exists(path):
            continue
        try:
            prov = (_jsonc(path).get("provider") or {}).get(model.get("providerID")) or {}
        except Exception:
            return {}
        entry = (prov.get("models") or {}).get(model.get("id"))
        base = (prov.get("options") or {}).get("baseURL")
        if entry is None or not base:
            return {}
        out = {"provider": model.get("providerID"), "baseURL": base, "served_id": entry.get("id") or model["id"],
               "reasoning_effort": (entry.get("options") or {}).get("reasoningEffort")}
        return {k: v for k, v in out.items() if v}
    return {}


def setup_fields(ep):
    """The coordinator's setup for a JR row: its api URL matched to a labtargets target, then that
    server's own report. ⚠️ Read at POST time, so post right after the round; a server no longer
    serving the model gives no fields rather than another model's."""
    api = (ep.get("baseURL") or "").rstrip("/").removesuffix("/v1")
    target = next((k for k, t in TARGETS.items() if t.get("api") == api), None)
    if not target:
        return {}, None
    sid = ep["served_id"]
    try:
        served = json.loads(urllib.request.urlopen(f"{api}/v1/models", timeout=15).read())["data"]
    except Exception:
        served = []
    if sid not in {m.get("id") for m in served}:
        print(f"  !! {api} is not serving {sid} now - setup fields omitted")
        return {"machine": TARGETS[target]["machine"]}, target
    facts = runtime_facts(api, sid) or container_facts(target, sid)
    if ep.get("reasoning_effort"):
        facts["thinking"] = ep["reasoning_effort"]   # what OpenCode sent, which overrides the server default
    return {"machine": TARGETS[target]["machine"], **facts}, target


def post(case, repeats, dry_run):
    """⛔ ONE ROW-SET PER COORDINATOR, ALL OR NOTHING: none until every condition has `repeats`
    finished runs."""
    runs = [json.load(open(os.path.join(case["results"], f)))
            for f in sorted(os.listdir(case["results"]) if os.path.isdir(case["results"]) else [])
            if f.endswith(".json")]
    by = {}
    for r in runs:
        m = r.get("coordinator_model") or {}
        by.setdefault(f"{m.get('providerID')}/{m.get('id')}", []).append(r)
    if not by:
        sys.exit(f"no runs in {case['results']}")
    suite, sets, refused = suite_for(case), [], []
    for coord, rs in sorted(by.items()):
        short = []
        # ⛔ A leaked run blocks its coordinator's post, and rows are only ever built from clean runs.
        leaked = [r for r in rs if r.get("outside_paths")]
        for c in case["conditions"]:
            finished = [r for r in rs if r.get("condition") == c and r.get("state") == "finished"]
            ok = [r for r in finished if not r.get("outside_paths")]
            if len(ok) < repeats:
                bad = [f"{r['run'].replace('deleg-', '')} {r['state']}" for r in rs
                       if r.get("condition") == c and r.get("state") != "finished"]
                reasons = []
                if bad:
                    reasons.append(", ".join(bad) + ": delete its .json and rerun")
                leaked_finished = [r for r in finished if r.get("outside_paths")]
                if leaked_finished:
                    reasons.append("; ".join(f"{r['run'].replace('deleg-', '')} reached outside the repo"
                                              for r in leaked_finished))
                short.append(f"{c} {len(ok)}/{repeats}" + (f" ({'; '.join(reasons)})" if reasons else ""))
        if leaked:
            refused.append(f"{coord}: not posted, run(s) reached outside the repo - "
                           + "; ".join(f"{r['run'].replace('deleg-', '')} ({r['outside_paths'][0]})"
                                        for r in leaked)
                           + "; delete its .json and rerun")
            continue
        if short:
            refused.append(f"{coord}: not posted, runs missing - {'; '.join(short)}")
            continue
        ep = next((r["coordinator_endpoint"] for r in rs if r.get("coordinator_endpoint")), None) \
            or coordinator_endpoint(rs[0]["coordinator_model"])
        fields, target = setup_fields(ep) if ep else ({}, None)
        sid = ep.get("served_id") if ep else rs[0]["coordinator_model"]["id"]
        rows = []
        for c in case["conditions"]:
            ok = sorted((r for r in rs if r.get("condition") == c and r.get("state") == "finished"
                         and not r.get("outside_paths")), key=lambda r: r["repeat"])
            total = ok[0]["planted_total"]
            med = lambda xs: statistics.median(xs)
            cfg = {"case": case["name"], "condition": c, "coordinator": coord, "served_id": sid,
                   "target": target, "reasoning_effort": (ep or {}).get("reasoning_effort"), "n": len(ok),
                   "planted_total": total,
                   "runs": [{"run": r["run"].replace("deleg-", ""), "found": r["planted_found"],
                             "wall_s": r["wall_s"], "worker_found": r.get("worker_found"),
                             "captured": r.get("captured")} for r in ok],
                   "tokens_out_median": med([r["coordinator_tokens"]["out"] for r in ok]),
                   "tokens_reason_median": med([r["coordinator_tokens"]["reason"] for r in ok]),
                   "worker_found": [r.get("worker_found") for r in ok],
                   "opencode": ok[-1].get("opencode")}
            notes = f"case {case['name']}, condition {c}, n={len(ok)}; runs in results/{case['name']}/"
            rows.append(suite.row(catalog_name(sid), f"{c}_found",
                                  round(med([100.0 * r["planted_found"] / total for r in ok]), 1),
                                  cases=len(ok) * total, config=cfg, notes=notes, **fields))
            rows.append(suite.row(catalog_name(sid), f"{c}_time", round(med([r["wall_s"] for r in ok]), 1),
                                  cases=len(ok), config=cfg, notes=notes, **fields))
        sets.append((coord, rows))
    for msg in refused:
        print(f"⛔ {msg}")
    if dry_run:
        for coord, rows in sets:
            print(f"== {coord}: {len(rows)} row(s), dry run - nothing posted")
            print(json.dumps(rows, indent=1))
        sys.exit(1 if refused else 0)
    mcp = jrsuite.connect("LLMDelegationTest") if sets else None
    for coord, rows in sets:
        bad = jrsuite.submit(mcp, rows)
        print(f"⛔ {coord}: {len(bad)} of {len(rows)} row(s) NOT recorded: {bad}" if bad
              else f"✓ {coord}: posted and confirmed {len(rows)} row(s)")
    if refused:
        sys.exit(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=("plant", "run", "summary", "post"))
    ap.add_argument("case")
    ap.add_argument("--conditions", help="comma-separated subset, in the order to run them")
    ap.add_argument("--repeats", type=int, default=2)
    ap.add_argument("--dry-run", action="store_true", help="post: print the rows, post nothing")
    ap.add_argument("--limit", type=int, default=1200, help="seconds before a run is called a timeout")
    ap.add_argument("--agent", action="append", default=[], metavar="PLACEHOLDER=NAME",
                    help="the OpenCode subagent a condition's {placeholder} names (default worker=worker, "
                         "self=self-worker)")
    a = ap.parse_args()
    for kv in a.agent:
        k, _, v = kv.partition("=")
        if k not in AGENTS or not v:
            sys.exit(f"--agent {kv}: expected one of {sorted(AGENTS)}=<subagent name>")
        AGENTS[k] = v
    case = load_case(a.case)
    if a.cmd == "plant":
        plant(case)
    elif a.cmd == "run":
        conds = a.conditions.split(",") if a.conditions else list(case["conditions"])
        unknown = [c for c in conds if c not in case["conditions"]]
        if unknown:
            sys.exit(f"not in the case file: {unknown}")
        run(case, conds, a.repeats, a.limit)
    elif a.cmd == "post":
        post(case, a.repeats, a.dry_run)
    else:
        summary(case)


if __name__ == "__main__":
    main()
