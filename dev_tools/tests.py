#!/usr/bin/env python3
"""Run the smoke tests faster.

    python3 dev_tools/tests.py full          every group, split into two runs that go at the same time
    python3 dev_tools/tests.py fast          the quick set (about 5 minutes): one or more groups for every part of the game
    python3 dev_tools/tests.py changed [REF] only the groups that what changed since REF (default: the last commit) touches
    python3 dev_tools/tests.py run _a,_b     the named groups (add --one to keep them in one run, in the suite's order)
    python3 dev_tools/tests.py plan [REF]    say which groups `changed` would run, and how long they take, without running them
    python3 dev_tools/tests.py times         the slowest groups of the last full run
    python3 dev_tools/tests.py pick [SECS]   choose the quick set again from the latest times (default budget 330 s of checks)

Each run gets its own save folder (XDG_DATA_HOME) and its own output folder (SMOKE_OUT), so two can run at once without sharing
saves or settings. Group times come from tests/smoke_times.json, which `full` rewrites. The list of quick groups is in
tests/smoke_groups.json.

Set GODOT to the Godot command (default: godot). Runs go through xvfb-run, as the tests need a screen.
"""
import json, os, re, subprocess, sys, time, threading

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SMOKE = os.path.join(ROOT, "tests", "smoke.gd")
TIMES = os.path.join(ROOT, "tests", "smoke_times.json")
GROUPS = os.path.join(ROOT, "tests", "smoke_groups.json")
GODOT = os.environ.get("GODOT", "godot")
TAG = os.environ.get("TESTS_TAG", "")      # set it when somebody else runs tests on this machine too: a word of your own for the folders in /tmp
START = "start: title and new game"     # the part of every run before the first group: the title, a new game and the town


def tail_groups():
    """The groups in the order the suite runs them (TAIL in smoke.gd)."""
    t = open(SMOKE).read()
    m = re.search(r"^const TAIL := \[(.*?)\]", t, re.S | re.M)
    return re.findall(r'"(_[a-z0-9_]+)"', m.group(1))


def bodies():
    """Each group's code, with the helper functions in smoke.gd that it calls folded in (one level)."""
    t = open(SMOKE).read().split("\n")
    funcs, name = {}, None
    for line in t:
        m = re.match(r"func (\w+)\(", line)
        if m:
            name = m.group(1); funcs[name] = []
        elif name and not line.startswith(("const ", "var ")):
            funcs[name].append(line)
    out, groups = {}, set(tail_groups())
    for g in groups:
        text = "\n".join(funcs.get(g, []))
        for h in set(re.findall(r"\b(_?[a-z]\w*)\(", text)):
            if h in funcs and h not in groups:
                text += "\n" + "\n".join(funcs[h])
        out[g] = text
    return out


def load_times():
    try:
        return {k: v / 1000.0 for k, v in json.load(open(TIMES)).items()}
    except (OSError, ValueError):
        return {}


def est(groups, times):
    return sum(times.get(g, 20.0) for g in groups) + times.get(START, 40.0)


def split(groups, times, n=2):
    """Split the groups into n runs of about the same length. Each run keeps the suite's order, and a group goes with the run
    that is shortest so far, taken from the slowest group down."""
    order = {g: i for i, g in enumerate(tail_groups())}
    runs = [[] for _ in range(n)]; load = [0.0] * n
    for g in sorted(groups, key=lambda g: -times.get(g, 20.0)):
        k = load.index(min(load)); runs[k].append(g); load[k] += times.get(g, 20.0)
    return [sorted(r, key=lambda g: order.get(g, 0)) for r in runs if r]


# ---- which groups a change touches

def src_names():
    """For each script in src/: the names other code reaches it by (its class_name, its autoload name, its file name)."""
    names = {}
    auto = dict(re.findall(r'^(\w+)="\*res://(src/[\w/]+\.gd)"', open(os.path.join(ROOT, "project.godot")).read(), re.M))
    for k, v in auto.items():
        names.setdefault(v, set()).add(k)
    for dp, _, fs in os.walk(os.path.join(ROOT, "src")):
        for f in fs:
            if not f.endswith(".gd"): continue
            rel = os.path.relpath(os.path.join(dp, f), ROOT)
            s = names.setdefault(rel, set()); s.add(os.path.basename(rel))
            m = re.search(r"^class_name (\w+)", open(os.path.join(dp, f)).read(), re.M)
            if m: s.add(m.group(1))
    return names


def changed_files(ref):
    out = subprocess.run(["git", "diff", "--name-only", ref], cwd=ROOT, capture_output=True, text=True).stdout.split()
    out += subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    return sorted(set(out))


def changed_symbols(ref, path):
    """The functions, constants and variables of a script that a change touched: those whose lines the diff adds or removes."""
    diff = subprocess.run(["git", "diff", "-U0", ref, "--", path], cwd=ROOT, capture_output=True, text=True).stdout
    full = os.path.join(ROOT, path)
    if not diff and os.path.exists(full):        # a new file: everything in it
        return set(re.findall(r"^(?:static )?(?:func|const|var) (\w+)", open(full).read(), re.M))
    lines = open(full).read().split("\n") if os.path.exists(full) else []
    owner, cur = [], None
    for line in lines:
        m = re.match(r"(?:static )?(?:func|const|var) (\w+)", line)
        if m: cur = m.group(1)
        owner.append(cur)
    syms = set()
    for m in re.finditer(r"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", diff, re.M):
        a, n = int(m.group(1)), int(m.group(2) or 1)
        for i in range(max(a - 1, 0), min(a - 1 + max(n, 1), len(owner))):
            if owner[i]: syms.add(owner[i])
    for line in diff.split("\n"):                # removed or renamed definitions
        m = re.match(r"^[-+](?:static )?(?:func|const|var) (\w+)", line)
        if m: syms.add(m.group(1))
    return syms


def src_funcs():
    """Every function in src/: (file, name) -> its code."""
    code = {}
    for dp, _, fs in os.walk(os.path.join(ROOT, "src")):
        for f in fs:
            if not f.endswith(".gd"): continue
            rel, cur = os.path.relpath(os.path.join(dp, f), ROOT), None
            for line in open(os.path.join(dp, f)):
                m = re.match(r"(?:static )?func (\w+)", line)
                if m: cur = (rel, m.group(1)); code[cur] = ""
                elif cur: code[cur] += line
    return code


ENGINE = {"_ready", "_process", "_physics_process", "_draw", "_input", "_unhandled_input", "_gui_input", "_init", "_notification", "_exit_tree"}


def widen(path, syms, names):
    """The changed names, and the functions anywhere in src/ that use one of them (one step out): (file, name) pairs. A use from
    another script counts only when it names this one (DB.TOURNEYS, Ring.cast), so a common word does not pull in the whole game."""
    code = src_funcs(); out = {(path, s) for s in syms if s not in ENGINE}
    quals = [n for n in names.get(path, ()) if not n.endswith(".gd")]
    for s in [s for (_, s) in out]:
        here = re.compile(r"\b%s\b" % re.escape(s))
        there = re.compile(r"\b(?:%s)\.%s\b" % ("|".join(map(re.escape, quals)), re.escape(s))) if quals else None
        for (f, fn), body in code.items():
            if fn in ENGINE or (f, fn) in out: continue
            if (f == path and here.search(body)) or (f != path and there and there.search(body)):
                out.add((f, fn))
    return out


def touched(ref):
    """The groups that the change since `ref` touches, and why."""
    files = changed_files(ref)
    names, bod = src_names(), bodies()
    fast = json.load(open(GROUPS))["fast"]
    pick, why = set(), []
    common = {"G", "DB"}                         # every group reaches these: go by what changed in them, not by their name
    for f in files:
        if f.endswith((".uid", ".import", ".md")) or f.startswith(("docs/", "dev_tools/", "art_src/")):
            continue
        if f.startswith("tests/smoke.gd"):
            syms = changed_symbols(ref, f)
            hit = [g for g in tail_groups() if g in syms]
            for h in syms - set(tail_groups()):                  # a helper the groups share: the groups that call it, or the quick set if nearly all do
                users = [g for g in tail_groups() if re.search(r"\b%s\(" % re.escape(h), bod[g])]
                hit += [g for g in (users if len(users) <= 40 else fast) if g not in hit]
            pick |= set(hit); why.append("%s: %s" % (f, ", ".join(hit) or "no group"))
        elif f.endswith(".gd") and f.startswith("src/"):
            syms = changed_symbols(ref, f); wide = widen(f, syms, names)
            pats = []
            for (wf, fn) in wide:
                q = [n for n in names.get(wf, ()) if not n.endswith(".gd")]
                if q: pats.append(r"\b(?:%s)\.%s\b" % ("|".join(map(re.escape, q)), re.escape(fn)))
            pat = re.compile("|".join(pats)) if pats else None
            hit = [g for g in tail_groups() if pat and pat.search(bod[g])]
            own = names.get(f, set()) - common
            if len(hit) < 2:                     # nothing calls the changed code by name: take the groups that use this script at all
                hit += [g for g in tail_groups() if g not in hit and any(re.search(r"\b%s\b" % re.escape(o), bod[g]) for o in own if not o.endswith(".gd"))]
            if not hit:
                hit = list(fast)
            pick |= set(hit); why.append("%s (%s): %d groups" % (f, ", ".join(sorted(syms))[:80], len(hit)))
        elif f.startswith("data/") and f.endswith(".json"):
            key = os.path.splitext(os.path.basename(f))[0]
            users = [s for s in names if key + ".json" in open(os.path.join(ROOT, s)).read()]
            hit = [g for g in tail_groups() if key in bod[g] or any(re.search(r"\b%s\b" % re.escape(o), bod[g]) for s in users for o in names[s] - common if not o.endswith(".gd"))]
            pick |= set(hit); why.append("%s: %d groups" % (f, len(hit)))
        elif f.startswith(("src/", "data/", "assets/", "project.godot")):
            why.append("%s: the quick set" % f); pick |= set(fast)
    if not pick and any(f.startswith(("src/", "data/", "assets/", "tests/")) for f in files):
        pick |= set(fast); why.append("nothing matched: the quick set")
    order = tail_groups()
    return [g for g in order if g in pick], why


# ---- running

def run(groups, label, out_lines):
    """One run of the named groups, with its own saves and output folder. Returns the number of failures."""
    home = "/tmp/smoke_home_%s%s" % (TAG, label); out = "/tmp/smoke_out_%s%s" % (TAG, label)
    os.makedirs(home, exist_ok=True); os.makedirs(out, exist_ok=True)
    env = dict(os.environ, XDG_DATA_HOME=home, SMOKE_OUT=out)
    cmd = ["xvfb-run", "-a", "-s", "-screen 0 1280x720x24", GODOT, "--path", ROOT, "--", "--smoke", "--tail", "--just=" + ",".join(groups)]
    fails, done, errors, engine, told = None, False, 0, "", set()
    with open(os.path.join(out, "log.txt"), "w") as log:
        p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
        for line in p.stdout:
            log.write(line)
            if line.startswith("  FAIL") or "SCRIPT ERROR" in line or "Parse Error" in line:
                out_lines.append("[%s] %s" % (label, line.rstrip()[:400]))
                if "SCRIPT ERROR" in line or "Parse Error" in line: errors += 1      # an error stops the group it is in: the checks after it never run
            if line.startswith("ERROR:"): engine = line.rstrip()[:300]      # 1.17.0: what the engine refused to do for a line of our own is a fault too: it draws nothing, and says so only here
            elif engine and "GDScript backtrace" in line:
                errors += engine not in told; engine in told or out_lines.append("[%s] %s" % (label, engine)); told.add(engine); engine = ""
            elif engine and not line.startswith("   at:"): engine = ""
            m = re.match(r"SMOKE DONE, failures: (\d+)", line)
            if m: fails, done = int(m.group(1)), True
        p.wait()
    if not done:
        out_lines.append("[%s] did not finish (see %s/log.txt)" % (label, out)); return 1
    return fails + errors


def run_all(groups, times, label="run", parallel=True):
    runs = split(groups, times, 2 if parallel and len(groups) > 1 else 1)
    print("%d groups in %d run(s), about %s" % (len(groups), len(runs), " and ".join("%.0f min" % (est(r, times) / 60) for r in runs)), flush=True)
    t0 = time.time(); lines, res = [], [None] * len(runs)
    def go(i): res[i] = run(runs[i], "%s%d" % (label, i + 1), lines)
    th = [threading.Thread(target=go, args=(i,)) for i in range(len(runs))]
    for x in th: x.start()
    for x in th: x.join()
    merged = {}
    for i in range(len(runs)):
        try:
            merged.update(json.load(open("/tmp/smoke_out_%s%s%d/smoke_times.json" % (TAG, label, i + 1))))
        except (OSError, ValueError):
            pass
    for l in lines: print(l)
    total = sum(res)
    print("SMOKE DONE, failures: %d (%.1f min)" % (total, (time.time() - t0) / 60))
    return total, merged


def main():
    a = sys.argv[1:] or ["help"]
    times = load_times()
    if a[0] == "full":
        fails, merged = run_all(tail_groups(), times, "full")
        if merged:
            old = json.load(open(TIMES)) if os.path.exists(TIMES) else {}
            old.update(merged); old.pop(START, None)
            starts = [json.load(open(p)).get(START) for p in ("/tmp/smoke_out_%sfull1/smoke_times.json" % TAG, "/tmp/smoke_out_%sfull2/smoke_times.json" % TAG) if os.path.exists(p)]
            if starts: old[START] = max(s for s in starts if s)
            json.dump(dict(sorted(old.items())), open(TIMES, "w"), indent=1)
        sys.exit(1 if fails else 0)
    if a[0] == "fast":
        sys.exit(1 if run_all(json.load(open(GROUPS))["fast"], times, "fast")[0] else 0)
    if a[0] == "run":                    # run _a,_b [--one]: --one keeps them in a single run, in the suite's order
        groups = [g for g in tail_groups() if g in a[1].split(",")]
        sys.exit(1 if run_all(groups, times, "run", parallel="--one" not in a)[0] else 0)
    if a[0] in ("changed", "plan"):
        groups, why = touched(a[1] if len(a) > 1 else "HEAD")
        for w in why: print("  " + w)
        print("%d groups, about %.0f min in two runs: %s" % (len(groups), max(est(r, times) for r in split(groups, times)) / 60 if groups else 0, ",".join(groups)))
        if a[0] == "changed" and groups:
            sys.exit(1 if run_all(groups, times, "chg")[0] else 0)
        return
    if a[0] == "pick":                   # choose the quick set again from the latest times: most scripts reached per second, up to a budget
        budget = float(a[1]) if len(a) > 1 else 330.0
        names, bod = src_names(), bodies(); cls = {}
        for f, ns in names.items():
            for n in ns:
                if not n.endswith(".gd") and n not in ("G", "DB"): cls[n] = f
        cover = {g: {f for n, f in cls.items() if re.search(r"\b%s\b" % re.escape(n), bod[g])} for g in tail_groups()}
        chosen, got, used = [], set(), 0.0
        while True:
            best, bs = None, 0.0
            for g in tail_groups():
                new = len(cover[g] - got); tg = times.get(g, 20.0)
                if g in chosen or new == 0 or used + tg > budget: continue
                if new / (tg + 3.0) > bs: bs, best = new / (tg + 3.0), g
            if not best: break
            chosen.append(best); got |= cover[best]; used += times.get(best, 20.0)
        if "_balance140" not in chosen: chosen.append("_balance140")            # the card and gear rules are always checked
        d = json.load(open(GROUPS)); d["fast"] = [g for g in tail_groups() if g in chosen]; json.dump(d, open(GROUPS, "w"), indent=1)
        print("%d groups, %.0f s of checks, reaching %d scripts: %s" % (len(chosen), used, len(got), ", ".join(d["fast"])))
        return
    if a[0] == "times":
        for k, v in sorted(times.items(), key=lambda kv: -kv[1])[:30]: print("%7.1f s  %s" % (v, k))
        print("%7.1f s  in all" % sum(times.values()))
        return
    print(__doc__)


if __name__ == "__main__":
    main()
