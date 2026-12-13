#!/usr/bin/env python3
"""Quick test (about 10 seconds): the small parts of trinity.py, without network or long waits.
Run it after every change; run test_trinity.py (about 7 minutes, real timings) before a release.
usage: python3 test/test_quick.py"""
import os
import shutil
import subprocess
import sys
import tempfile
import time
import importlib.util

TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("trinity", os.path.join(TOOL, "trinity.py"))
t = importlib.util.module_from_spec(spec)
spec.loader.exec_module(t)

passed, failed = 0, []


def check(name, cond, detail=""):
    global passed
    if cond:
        passed += 1
        print("PASS  " + name, flush=True)
    else:
        failed.append(name)
        print("FAIL  %s  %s" % (name, str(detail)[:400]), flush=True)


print("Trinity VCD quick test - Python %s on %s" % (sys.version.split()[0], sys.platform))

# messages: every language has every message, and each one formats
keys = set(t.TEXT["en"])
check("안내 문구: 5개 언어 모두 같은 항목", all(set(v) == keys for v in t.TEXT.values()),
      {k: sorted(keys ^ set(v)) for k, v in t.TEXT.items()})
bad = []
for lang, msgs in t.TEXT.items():
    for k, s in msgs.items():
        try:
            s.format("a", "b", "c")
        except (IndexError, KeyError, ValueError) as e:
            bad.append("%s.%s: %s" % (lang, k, e))
check("안내 문구: 빈칸({0}) 모양 맞음", not bad, bad)
t.LANG = "xx"
check("모르는 언어 → 영어", t.T("noGit") == t.TEXT["en"]["noGit"])
t.LANG = "ko"
check("한국어 안내", "git" in t.T("noGit") and t.T("offline", "github.com").count("github.com") == 1)

# server name from a remote address (used for the quick 'no internet' check)
cases = {
    "https://github.com/o/r.git": "github.com",
    "https://user:token@github.com/o/r.git": "github.com",
    "git@github.com:o/r.git": "github.com",
    "ssh://git@gitlab.example.com:2222/o/r.git": "gitlab.example.com",
    "C:/repos/remote.git": None,
    "C:\\repos\\remote.git": None,
    "/srv/git/remote.git": None,
    "file:///srv/git/remote.git": None,
    "": None,
}
wrong = {u: t.remote_host(u) for u, h in cases.items() if t.remote_host(u) != h}
check("서버 이름 찾기(주소 9가지)", not wrong, wrong)

# git writes UTC times with "Z"; Python 3.8 must still read them
check("시각 읽기(Z·+09:00 둘 다)", t.iso_local("2026-12-13T07:00:00Z") == t.iso_local("2026-12-13T16:00:00+09:00"))

# one baton = one line
check("바통 한 줄로", t.one_line("a\nb\r\n c\t d  ") == "a b c d" and t.one_line(None) == "")

# command line
for argv in (["--version"], ["watch", "--help"], ["install", "--help"]):
    p = subprocess.run([sys.executable, os.path.join(TOOL, "trinity.py")] + argv, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT)
    out = p.stdout.decode("utf-8", "replace")
    check("명령 %s" % " ".join(argv), p.returncode == 0 and ("1." in out or "--" in out), out[:200])
p = subprocess.run([sys.executable, os.path.join(TOOL, "trinity.py"), "--help"], stdout=subprocess.PIPE)
check("도움말에 끝 번호 설명", b"exit codes" in p.stdout)

# upload order, not clocks: a tiny repo whose last commit has a clock 3 hours behind
d = tempfile.mkdtemp(prefix="trinity_quick_")
try:
    G = lambda *a, **kw: subprocess.run(["git", "-C", d, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a),
                                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
    subprocess.run(["git", "init", "-q", d])
    for f, text in (("a.md", "1"), ("b.md", "2")):
        with open(os.path.join(d, f), "w") as fh:
            fh.write(text + "\n")
        G("add", "-A")
        G("commit", "-qm", f)
    old = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 3 * 3600))
    with open(os.path.join(d, "a.md"), "a") as fh:
        fh.write("late clock\n")
    G("commit", "-qam", "late", env=dict(os.environ, GIT_AUTHOR_DATE=old, GIT_COMMITTER_DATE=old))
    G("update-ref", "refs/remotes/origin/main", "HEAD")
    rank, when = t.history_order({"repo": d, "branch": "main"}, ["a.md", "b.md"])
    check("올린 순서로 최신 판단(시계가 늦어도)", rank.get("a.md") == 0 and rank.get("b.md") == 1, rank)
    check("시각도 같이 읽음", when.get("a.md") is not None and when["a.md"] < when["b.md"], when)
finally:
    shutil.rmtree(d, ignore_errors=True)

# update: what changed since a version, and the person's 'You do' lines
r = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "trinity.py"),
                    "changes", "--since", "1.1.1"], capture_output=True, text=True, encoding="utf-8",
                   env=dict(os.environ, PYTHONIOENCODING="utf-8"))
check("업데이트: 바뀐 점·사람이 할 일 보여 줌", r.returncode == 0 and "## 1.1.2" in r.stdout
      and "## 1.1.1" not in r.stdout and "== You do" in r.stdout, r.stdout[-300:])

# room rules for the app rooms: filled in with the repo, this room's file and the handoff file
d = tempfile.mkdtemp(prefix="trinity_rules_")
try:
    subprocess.run(["git", "init", "-q", d])
    subprocess.run(["git", "-C", d, "remote", "add", "origin", "https://github.com/someone/notes.git"])
    cfg = {"repo": d, "sources": [{"name": "voice", "file": "n/voice.md"}, {"name": "duet", "file": "n/duet.md"}],
           "handoff": "n/handoff.md", "replies": "n/replies.md"}
    check("규칙: 저장소 이름 읽음", t.repo_slug(cfg) == "someone/notes", t.repo_slug(cfg))
    txt = "\n".join(t.rules_text(cfg, "duet"))
    check("규칙: 방 파일·이어받기·다른 파일 채움",
          "n/duet.md" in txt and "n/handoff.md" in txt and "n/voice.md" in txt and "{" not in txt, txt)
    allt = "\n".join(t.rules_all_text(cfg))
    check("공용 규칙: 모든 방 파일·이어받기 한 번에",
          "voice" in allt and "duet" in allt and "n/voice.md" in allt and "n/duet.md" in allt
          and "n/handoff.md" in allt and "{" not in allt, allt)
    ro = t.rules_all_text(cfg, ["duet"])
    check("공용 규칙: 쓰기 방만 고르면 다른 파일은 읽기만", "voice →" not in ro[0] and "duet → n/duet.md" in ro[0]
          and "n/voice.md" in ro[1], ro)
finally:
    shutil.rmtree(d, ignore_errors=True)

print("")
print("RESULT: %d PASS / %d FAIL" % (passed, len(failed)))
if failed:
    print("FAILED: " + ", ".join(failed))
sys.exit(1 if failed else 0)
