#!/usr/bin/env python3
"""Quick test (about 10 seconds): the small parts of trinity.py, without network or long waits.
Run it after every change; run test_trinity.py (about 7 minutes, real timings) before a release.
usage: python3 test/test_quick.py"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import importlib.util
import io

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
            s.format("a", "b", "c", "d")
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
    rd = [t.RULES[l][1] for l in ("ko", "en")] + [t.RULES_ALL[l][1] for l in ("ko", "en")]
    check("앱 방 읽기 범위: 마지막으로 쓴 줄 다음부터 끝까지 전부, 못 찾으면 끝 40줄, 40줄 넘으면 끊어 읽고 요약(한·영 4곳, '끝 10줄' 없음)",
          all("40" in x and "10" not in x for x in rd) and all("마지막으로 쓴 줄 다음부터 끝까지 전부" in x.replace("(이 방 파일의 줄, 또는 [이 방 이름]이 붙은 줄) ", " ") for x in rd[0::2])
          and all("EVERYTHING after the last line this room wrote" in x.replace(" (a line in this room's file, or one starting with [this room's name])", "")
                  for x in rd[1::2]), rd)
    every = {l: ["\n".join(t.RULES[l]), "\n".join(t.RULES_ALL[l])] for l in ("ko", "en")}
    want = {"ko": ["'확인할까요?' 묻지 말고", "빠짐없이 전부", "다른 방에서 있었던 일부터", "실제 현지 시각", "'(추정)'", "잘못 알아들었으면", "어떻게 고칠지"],
            "en": ["do NOT ask \"shall I check?\"", "ALL the", "what happened in the other rooms", "real local time", "'(estimate)'", "misunderstood", "how you will fix it"]}
    miss = [(l, w) for l in want for x in every[l] for w in want[l] if w not in x]
    inb = [t.TEXT[l]["inboxNew"] for l in t.TEXT]
    check("코드방 매 턴 안내 문구(5개 언어)도 같은 말투: 묻지 말고, 첫 답 첫머리에 다른 방 일을 먼저 알리기",
          len(inb) == 5 and all(("{0}" in x) for x in inb) and "'확인할까요?' 묻지 말고" in t.TEXT["ko"]["inboxNew"]
          and "저쪽 방(방 이름)에서 이렇게 해서 이런 얘기를 하셨네요" in t.TEXT["ko"]["inboxNew"]
          and "START your first answer" in t.TEXT["en"]["inboxNew"], inb)
    here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    setup = io.open(os.path.join(here, "SETUP-FOR-AI.md"), encoding="utf-8").read()
    rd_me = io.open(os.path.join(here, "README.md"), encoding="utf-8").read()
    need = ["## 0-1. One start screen, one \"yes\"", "saving included - you will not be asked again", "signed in to claude.ai",
            "permission window", "browser tool", "Do not leave the paste to the user", "never sign in", "Not from the phone app",
            "**replace** it with the new text", "open the instructions again and check",
            "first answer starts with", "(estimate)", "what you got wrong", "every question the installing AI asks is understood and answered"]
    gone = ["the user pastes it", "the paste is the one step left to the user", "**ASK** the user \"Shall I also set up the rules"]
    lost = [w for w in need if w.lower() not in setup.lower()] + [w for w in gone if w in setup]
    check("설치 안내(SETUP-FOR-AI): 처음 한 화면·'네' 한 번(저장 포함)·로그인/허용 창/브라우저 도구 미리 안내·AI가 지시문 직접 넣고 저장·확인, 사람 붙여넣기 없음, 코드방 규칙 2·3·4·5",
          not lost, lost)
    check("README 맨 앞(한·영): '설치하는 AI가 묻는 것을 다 이해하고 답해야 정상 작동'",
          "설치하는 AI가 묻는 것을 다 이해하고 답해야 정상 작동합니다" in rd_me and "every question the installing AI asks is understood and answered" in rd_me
          and "붙여넣기·저장** 한 번이면 끝" not in rd_me)
    check("앱 방 지시문 기본값 5가지(파일 전부 읽기·묻지 말고 먼저 확인·다른 방 일 먼저 말하기·실제 시각/추정·잘못 알아들으면 먼저 말하기) 한·영 모두", not miss, miss)
finally:
    shutil.rmtree(d, ignore_errors=True)

# 1.1.4: hooks already there are recognised (also through a room-start script), and only one watch owns the computer
d = tempfile.mkdtemp(prefix="tq_hooks_")
try:
    scr = os.path.join(d, "start.ps1")
    with open(scr, "w", encoding="utf-8") as fh:
        fh.write("& python E:/x/trinity-vcd/trinity.py hook\n")
    other = os.path.join(d, "other.ps1")
    with open(other, "w", encoding="utf-8") as fh:
        fh.write("Write-Output hi\n")
    check("훅: Trinity 직접 실행 알아봄", t._runs_trinity('"C:/py/python.exe" "D:/t/trinity.py" inbox'))
    check("훅: 시작 스크립트 안의 Trinity도 알아봄", t._runs_trinity("powershell -File %s" % scr))
    check("훅: 상관없는 스크립트는 아님", not t._runs_trinity("powershell -File %s" % other))
    sj = os.path.join(d, "settings.json")
    with open(sj, "w", encoding="utf-8") as fh:
        fh.write('{"hooks":{"SessionStart":[{"hooks":[{"type":"command","command":"a"}]}],'
                 '"UserPromptSubmit":[{"matcher":"","hooks":[{"type":"command","command":"b"}]}]},"x":1}')
    check("훅: 설정 파일 읽기", sorted(t._hook_commands(sj)) == [("SessionStart", "a"), ("UserPromptSubmit", "b")],
          t._hook_commands(sj))
    old = {"type": "command", "command": '"C:/py/python.exe" "D:/t/trinity.py" guard'}
    new = {"type": "command", "command": "C:/py/python.exe", "args": ["D:/t/trinity.py", "guard"]}
    check("훅: 옛 한 줄 Trinity 훅(PowerShell에서 깨짐)을 알아봄", t._old_trinity_hook("PreToolUse", old))
    check("훅: 새 형식·시작 스크립트·남의 훅은 건드리지 않음",
          not t._old_trinity_hook("PreToolUse", new) and not t._old_trinity_hook("SessionStart", {"command": "powershell -File E:/x/trinity.py hook"})
          and not t._old_trinity_hook("PreToolUse", {"command": "echo hi"}) and not t._old_trinity_hook("Stop", old))
    check("훅: args 형식도 Trinity로 알아봄", t._runs_trinity(t._hook_line(new)))
    i1 = t.line_id("memo/duet.md", "- 가격표 고쳐")
    check("확인1: 줄 번호는 같은 줄이면 같고(#+6자리), 파일이 다르면 다름",
          re.match(r"^#[0-9a-f]{6}$", i1) and i1 == t.line_id("memo/duet.md", "- 가격표 고쳐  ") and i1 != t.line_id("memo/voice.md", "- 가격표 고쳐"), i1)
    check("확인1: 답 줄 알아봄(번호 뒤에 글자·숫자가 더 붙으면 아님)",
          t.ANSWER_RE.search("- %s 이해: x / 했음" % i1) and not t.ANSWER_RE.search("color #a1b2c3d4"))
    c = {"repo": d, "stateDir": d}
    a1 = t.claim_watch(c)
    a2 = t.claim_watch(c)
    check("감시 한 개만: 새로 켠 쪽이 주인, 옛 감시는 물러남", t.still_owner(c, a2) and not t.still_owner(c, a1))
finally:
    shutil.rmtree(d, ignore_errors=True)

# 1.1.5: the three checks
pf = {
    "git push": "W",
    "git -C sub/x push origin HEAD:main": os.path.join("W", "sub/x"),
    'cd "D:/a b"; git add -A; git commit -m x; git push': os.path.join("W", "D:/a b"),
    "Set-Location E:\\t; git push -q origin main": os.path.join("W", "E:\\t"),
    "git status; git log": None,
    "echo pushd; git fetch": None,
}
wrong = {k: t.push_folder(k, "W") for k, v in pf.items() if t.push_folder(k, "W") != v}
check("확인2: push가 어느 폴더에서 도는지 읽음(6가지)", not wrong, wrong)
dry = {"git push --dry-run https://github.com/o/r.git HEAD:refs/heads/zz-auth-check": True, "git push -n origin main": True,
       "git -C x push -qn origin main": True, "git push origin main": False, "git push --no-verify origin main": False,
       "git push --dry-run origin main; git push origin main": False, "git status": False,
       "git push -u origin main && git log -n 3": False,
       # boundaries (checked against real git: -fn and 'git -c x push -n' send nothing; -onx is a real push with option 'nx')
       "git push -fn origin main": True, "git -c x=y push -n origin": True, "git push -onx origin main": False,
       "git push -o n origin main": False, "git push --push-option -n origin": False, "git push origin -- -n": False,
       "git push -n x && git push y": False, 'git push origin "-n"': False}
wrong = {k: t.only_dry_pushes(k) for k, v in dry.items() if t.only_dry_pushes(k) != v}
check("확인2: 시험으로만 올려 보는 push(--dry-run, -n, -fn)는 묻지 않고, 진짜 push는 물음(-onx·-o 값·-- 뒤·&& 둘째 push·따옴표 포함 16가지)", not wrong, wrong)

# check 1 list (Gemini review 12/15): what counts as an answer, what counts as 'seen', how long lines are kept, rooms kept apart
d = tempfile.mkdtemp(prefix="tq_pend_")
try:
    import json as _j
    from datetime import datetime as _dt, timedelta as _td
    os.makedirs(os.path.join(d, "n"))
    c = {"repo": d, "sources": [{"name": "duet", "file": "n/duet.md"}], "handoff": "n/h.md", "replies": "n/r.md"}
    def notes(*lines):
        with io.open(os.path.join(d, "n", "duet.md"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
    _sd, _rf, _say = t.state_dir, t.read_file, t.say
    t.state_dir, t.read_file = (lambda c_: d), (lambda c_, f: [])
    out = []
    t.say = lambda *a: out.extend(a)
    notes("- [코드방 받음 19:00] #aaaaaa 질문 받음. 확인 뒤 답 줄.", "- 색 #bbbbbb 로 칠함", "- #cccccc 이해: 고침 / 했음",
          "- #dddddd understood: fixed / done")
    got = t.answered_ids(c, ["#aaaaaa", "#bbbbbb", "#cccccc", "#dddddd"])
    check("확인1: 답 = 번호+답 낱말(이해·했음·understood…)이 같은 줄에 — '받음' 줄·우연한 #abcdef는 답 아님",
          got == {"#cccccc", "#dddddd"}, got)
    notes("- 시작")
    many = [("#%06x" % (0x100000 + k), "[duet]", "줄 %d" % k) for k in range(120)]
    t.show_lines(c, "roomA", many)
    pend = t.load_pending(c)
    seen = [p for p in pend if "roomA" in (p.get("rooms") or [])]
    check("확인1: 화면에 실제로 나온 줄(앞 100개)만 '이 방이 본 줄' — 잘려서 안 나온 20개는 안 셈",
          len(pend) == 120 and len(seen) == 100 and all(p["id"] in {i for i, _, _ in many[:100]} for p in seen), (len(pend), len(seen)))
    check("확인1: 방끼리 안 섞임 — 다른 방(roomB)은 본 줄 0개", not [p for p in pend if "roomB" in (p.get("rooms") or [])])
    old = (_dt.now() - _td(days=31)).strftime("%Y-%m-%d %H:%M")
    t.save_pending(c, [{"id": "#eeeeee", "t": old, "rooms": []}] + pend)
    ids = {p["id"] for p in t.load_pending(c)}
    check("확인1: 답 없는 줄은 30일 동안 남고(개수로 밀려 사라지지 않음), 30일 지난 줄만 정리", "#eeeeee" not in ids and len(ids) == 120,
          len(ids))
finally:
    t.state_dir, t.read_file, t.say = _sd, _rf, _say
    shutil.rmtree(d, ignore_errors=True)

# install again: the first backup (from before Trinity) is never overwritten
d = tempfile.mkdtemp(prefix="tq_bak_")
try:
    import argparse as _ap, json as _j
    os.makedirs(os.path.join(d, ".claude"))
    sp = os.path.join(d, ".claude", "settings.json")
    orig = {"model": "x", "hooks": {"UserPromptSubmit": [{"hooks": [{"type": "command", "command": "\"python\" \"%s\" inbox" % os.path.join(TOOL, "trinity.py")}]}]}}
    with open(sp, "w", encoding="utf-8") as fh:
        _j.dump(orig, fh)
    _say = t.say
    t.say = lambda *a: None
    os.environ["TRINITY_CLAUDE_USER_SETTINGS"] = os.path.join(d, "none.json")
    a_ = _ap.Namespace(config=None, no_hooks=False)
    t._install_hooks(a_, d, os.path.join(d, "trinity.json"))
    first = io.open(sp + ".trinity-bak", encoding="utf-8").read()
    with open(sp, "w", encoding="utf-8") as fh:           # an old one-line hook again: install has something to rewrite
        _j.dump(orig, fh)
    time.sleep(1.1)
    t._install_hooks(a_, d, os.path.join(d, "trinity.json"))
    baks = [f for f in os.listdir(os.path.join(d, ".claude")) if ".trinity-bak" in f]
    check("설치 두 번: 첫 백업(.trinity-bak)은 덮어쓰지 않고, 다음 백업은 시각 붙여 따로",
          io.open(sp + ".trinity-bak", encoding="utf-8").read() == first and len(baks) == 2, baks)
finally:
    t.say = _say
    os.environ.pop("TRINITY_CLAUDE_USER_SETTINGS", None)
    shutil.rmtree(d, ignore_errors=True)
d = tempfile.mkdtemp(prefix="tq_chk_")
try:
    import json as _j
    tr = os.path.join(d, "t.jsonl")
    def turn(*rows):
        with open(tr, "w", encoding="utf-8") as fh:
            fh.write("\n".join(_j.dumps(r) for r in rows) + "\n")
    U = {"type": "user", "message": {"content": "해 줘"}}
    R = {"type": "user", "message": {"content": [{"type": "tool_result", "content": "ok"}]}}
    A = lambda name: {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": name, "input": {}}]}}
    T_ = {"type": "assistant", "message": {"content": [{"type": "text", "text": "답"}]}}
    turn(U, A("Edit"), R, T_)
    check("확인3: 이번 턴에 고쳤으면 점검 대상", t.worked_this_turn(tr))
    turn(A("Edit"), R, U, A("Read"), R, T_)
    check("확인3: 읽기만 한 턴·말만 한 턴은 점검 안 함", not t.worked_this_turn(tr))
    turn(U, A("Bash"), R, T_)
    run = lambda cmd, data: subprocess.run([sys.executable, os.path.join(TOOL, "trinity.py"), cmd], input=_j.dumps(data).encode(),
                                           stdout=subprocess.PIPE, env=dict(os.environ, PYTHONIOENCODING="utf-8")).stdout.decode("utf-8")
    o = run("check", {"transcript_path": tr, "stop_hook_active": False})
    check("확인3: 점검할 원문 줄이 없으면 고친 턴이어도 그냥 끝냄(매 턴 뜨지 않음)", o.strip() == "", o)
    check("확인3: 두 번째는 그냥 끝냄(무한 반복 없음)", run("check", {"transcript_path": tr, "stop_hook_active": True}).strip() == "")
finally:
    shutil.rmtree(d, ignore_errors=True)

# 1.1.6 (remove-and-reinstall test 12/17): full Python path for people, remove hooks by hand, first push lists files
import json as _j
if os.name == "nt":
    d = tempfile.mkdtemp(prefix="tq_py_")
    try:
        loc = os.path.join(d, "Local")
        exe = os.path.join(loc, "Programs", "Python", "Python311", "python.exe")
        env = {"LOCALAPPDATA": loc, "APPDATA": os.path.join(d, "Roaming")}
        p1, n1 = t.human_python(exe, env)
        real = os.path.join(loc, "Packages", "Claude_abc123", "LocalCache", "Local", "Programs", "Python", "Python311", "python.exe")
        os.makedirs(os.path.dirname(real))
        open(real, "w").close()
        p2, n2 = t.human_python(exe, env)
        p3, n3 = t.human_python("C:\\Python311\\python.exe", env)
        check("사람용 명령: 앱 전용 저장소(가상화) 파이썬이면 실제 경로 + 안내, 그냥 Programs면 '안 보일 수 있음', 보통 경로는 안내 없음",
              p1 == exe and "not found" in n1 and p2 == real and "Claude" in n2 and "private" in n2
              and p3 == "C:\\Python311\\python.exe" and n3 == "", [(p1, n1), (p2, n2), (p3, n3)])
    finally:
        shutil.rmtree(d, ignore_errors=True)
else:
    check("사람용 명령: 맥·리눅스는 파이썬 전체 경로 그대로", t.human_python() == (os.path.abspath(sys.executable), ""))
p = subprocess.run([sys.executable, os.path.join(TOOL, "trinity.py"), "uninstall", "--help"], stdout=subprocess.PIPE)
check("명령 uninstall --hooks 있음", b"--hooks" in p.stdout, p.stdout[-300:])
err = ("warning: in the working copy of 'trinity/handoff.md', LF will be replaced by CRLF the next time Git touches it\n"
       "Author identity unknown\n\n*** Please tell me who you are.\n\nfatal: unable to auto-detect email address (got 'x@y.(none)')\n")
check("git 실패 이유: warning 줄이 아니라 fatal/error 줄", t.git_reason(err).startswith("fatal: unable to auto-detect email")
      and t.git_reason("warning: a\nsomething broke\n") == "something broke" and t.git_reason("", "?") == "?", t.git_reason(err))
src = io.open(os.path.join(TOOL, "trinity.py"), encoding="utf-8").read()
check("사람용 안내에 'python \"…\"'만 있는 줄 없음(전체 경로로)", 'py = "python" if IS_WIN else "python3"' not in src)

d = tempfile.mkdtemp(prefix="tq_unhook_")
try:
    os.makedirs(os.path.join(d, ".claude"))
    sp = os.path.join(d, ".claude", "settings.json")
    boot = ["-c", "x", "D:/트리니티 폴더/trinity.py"]
    orig = {"model": "x", "permissions": {"allow": ["Bash(ls)"]}, "hooks": {
        "SessionStart": [{"hooks": [{"type": "command", "command": "C:/py/python.exe", "args": boot + ["hook"]}]}],
        "UserPromptSubmit": [{"hooks": [{"type": "command", "command": "\"python\" \"D:/t/trinity.py\" inbox"}]}],
        "PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": "C:/py/python.exe", "args": boot + ["guard"]},
                                                                {"type": "command", "command": "echo mine"}]},
                       {"matcher": "Edit", "hooks": [{"type": "command", "command": "echo edit"}]}],
        "Stop": [{"hooks": [{"type": "command", "command": "C:/py/python.exe", "args": boot + ["check"]}]}]}}
    with io.open(sp, "w", encoding="utf-8") as fh:
        _j.dump(orig, fh, ensure_ascii=False)
    os.environ["TRINITY_CLAUDE_USER_SETTINGS"] = os.path.join(d, "none.json")
    _say = t.say
    t.say = lambda *a: None
    ok, removed, elsewhere = t.remove_hooks(d)
    got = _j.load(io.open(sp, encoding="utf-8"))
    want = {"model": "x", "permissions": {"allow": ["Bash(ls)"]}, "hooks": {
        "PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": "echo mine"}]},
                       {"matcher": "Edit", "hooks": [{"type": "command", "command": "echo edit"}]}]}}
    check("지우기 --hooks: trinity.py 훅 4개(새·옛 형식)만 빼고 다른 훅·설정은 그대로, 빈 칸 정리, 지우기 전 파일 남김",
          ok and sorted(removed) == ["PreToolUse", "SessionStart", "Stop", "UserPromptSubmit"] and got == want
          and _j.load(io.open(sp + ".trinity-uninstall-bak", encoding="utf-8")) == orig, (removed, got))
    ok2, removed2, _ = t.remove_hooks(d)
    check("지우기 --hooks 두 번: 뺄 것 없음, 파일 그대로", ok2 and removed2 == [] and _j.load(io.open(sp, encoding="utf-8")) == want)
    if os.name == "nt":                  # the same with Windows PowerShell only (no Python a person can run)
        with io.open(sp, "w", encoding="utf-8") as fh:
            _j.dump(orig, fh, ensure_ascii=False)
        os.remove(sp + ".trinity-uninstall-bak")
        ps = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(TOOL, "trinity-unhook.ps1"),
                             "-Repo", d], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        out = ps.stdout.decode("utf-8", "replace")
        try:
            got_ps = _j.load(io.open(sp, encoding="utf-8"))
        except ValueError as e:
            got_ps = str(e)
        check("지우기(파이썬 없이, trinity-unhook.ps1): 파이썬과 같은 결과, BOM 없는 JSON, 지우기 전 파일 남김",
              ps.returncode == 0 and got_ps == want and "[OK] removed" in out and os.path.isfile(sp + ".trinity-uninstall-bak")
              and not open(sp, "rb").read(3) == b"\xef\xbb\xbf", (ps.returncode, out, ps.stderr[-300:], got_ps))
    t.say = _say
finally:
    os.environ.pop("TRINITY_CLAUDE_USER_SETTINGS", None)
    shutil.rmtree(d, ignore_errors=True)

if os.name != "nt" and shutil.which("bash"):   # the double-click remove file for Mac/Linux, really run (test folder only)
    BASH = shutil.which("bash")    # full path: one run below has only a fake folder in PATH
    d = tempfile.mkdtemp(prefix="tq_unmac_")
    try:
        repo, fake = os.path.join(d, "notes"), os.path.join(d, "fakebin")
        os.makedirs(os.path.join(repo, ".claude"))
        os.makedirs(fake)
        subprocess.run(["git", "init", "-q", repo])
        sp = os.path.join(repo, ".claude", "settings.json")
        cfg = os.path.join(d, "trinity.json")
        with io.open(cfg, "w", encoding="utf-8") as fh:
            _j.dump({"repo": repo, "branch": "main", "sources": [{"name": "duet", "file": "duet.md"}],
                    "handoff": "handoff.md", "replies": "replies.md", "lang": "en"}, fh)
        env = dict(os.environ, TRINITY_CONFIG=cfg, TRINITY_CLAUDE_USER_SETTINGS=os.path.join(d, "none.json"))

        def run_mac(answer, path=None):
            with io.open(sp, "w", encoding="utf-8") as fh:
                _j.dump(orig, fh, ensure_ascii=False)
            if os.path.exists(sp + ".trinity-uninstall-bak"):
                os.remove(sp + ".trinity-uninstall-bak")
            e = dict(env, PATH=path) if path else env
            r = subprocess.run([BASH, os.path.join(TOOL, "uninstall-mac.command")], input=answer.encode(),
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=e, timeout=120)
            return r.returncode, r.stdout.decode("utf-8", "replace"), _j.load(io.open(sp, encoding="utf-8"))

        rc, out, got = run_mac("Y\n\n")
        check("맥 지우기 파일(uninstall-mac.command) 실제 실행 'Y': Trinity 훅 4개만 빠짐, 다른 것 그대로, 지우기 전 파일 남김",
              rc == 0 and got == want and "[OK] removed the Trinity hooks" in out and os.path.isfile(sp + ".trinity-uninstall-bak"),
              (rc, out[-600:], got))
        rc, out, got = run_mac("n\n\n")
        check("맥 지우기 파일 'Y' 말고 다른 답: 아무것도 안 바뀜", rc == 0 and got == orig and "removed" not in out, (rc, out[-400:]))
        with io.open(os.path.join(fake, "python3"), "w") as fh:     # a python3 older than 3.8
            fh.write('#!/bin/sh\nif [ "$1" = "-V" ]; then echo "Python 3.7.9"; exit 0; fi\nexit 1\n')
        os.chmod(os.path.join(fake, "python3"), 0o755)
        os.symlink(shutil.which("dirname"), os.path.join(fake, "dirname"))
        rc, out, got = run_mac("Y\n\n", path=fake)
        check("맥 지우기 파일: 파이썬 3.8보다 낮으면 멈추고 안내, 설정 그대로",
              rc == 0 and got == orig and "older than 3.8" in out and "3.7.9" in out, (rc, out[-400:]))
        os.remove(os.path.join(fake, "python3"))
        rc, out, got = run_mac("Y\n\n", path=fake)
        check("맥 지우기 파일: python3 없으면 설치 안내, 설정 그대로",
              rc == 0 and got == orig and "python3 is not installed" in out, (rc, out[-400:]))
    finally:
        shutil.rmtree(d, ignore_errors=True)

d = tempfile.mkdtemp(prefix="tq_first_")
try:
    w, bare = os.path.join(d, "w"), os.path.join(d, "r.git")
    G = lambda *a: subprocess.run(["git", "-C", w, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a),
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["git", "init", "-q", "--bare", bare])
    subprocess.run(["git", "init", "-q", w])
    G("checkout", "-q", "-b", "main")
    G("remote", "add", "origin", bare)
    for f in ("app.py", "화면/첫 화면.html"):
        os.makedirs(os.path.dirname(os.path.join(w, f)) or w, exist_ok=True)
        with open(os.path.join(w, f), "w") as fh:
            fh.write("x\n")
        G("add", "-A")
        G("commit", "-qm", "add " + f)
    t.LANG = "en"
    q1 = t.push_question(w)
    check("확인2 첫 push(업스트림 없음): 커밋 2개와 그 파일 목록(바뀐 파일 '-' 아님)",
          "2 commit(s)" in q1 and "app.py" in q1 and "화면/첫 화면.html" in q1 and "(files: -)" not in q1, q1)
    G("push", "-q", "-u", "origin", "main")
    with open(os.path.join(w, "app.py"), "a") as fh:
        fh.write("y\n")
    G("commit", "-qam", "fix app")
    q2 = t.push_question(w)
    check("확인2 다음 push(업스트림 있음): 새 커밋 1개·그 파일만", "1 commit(s)" in q2 and "app.py" in q2 and "html" not in q2, q2)
    G("push", "-q")
    G("checkout", "-q", "-b", "새가지")
    with open(os.path.join(w, "b.py"), "w") as fh:
        fh.write("b\n")
    G("add", "-A"); G("commit", "-qm", "new branch")
    q3 = t.push_question(w)
    check("확인2 새 가지 첫 push: 원격에 없는 커밋만(1개, b.py)", "1 commit(s)" in q3 and "b.py" in q3 and "app.py" not in q3, q3)
finally:
    t.LANG = "ko"
    shutil.rmtree(d, ignore_errors=True)

print("")
print("RESULT: %d PASS / %d FAIL" % (passed, len(failed)))
if failed:
    print("FAILED: " + ", ".join(failed))
sys.exit(1 if failed else 0)
