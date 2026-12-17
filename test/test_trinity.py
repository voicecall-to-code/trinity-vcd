#!/usr/bin/env python3
"""Full test of Trinity VCD on throw-away repos (your real repo is never touched).
Prints PASS / FAIL per case and a total.   usage: python3 test/test_trinity.py
Takes about 5 minutes (it waits for real 1-minute and 30-second timings)."""
import json
import os
import re
import shutil
import socket
import stat
import threading
import subprocess
import sys
import tempfile
import time

TOOL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IS_WIN = os.name == "nt"
PROG_VERSION = re.search(r'^VERSION = "([^"]+)"', open(os.path.join(TOOL, "trinity.py"), encoding="utf-8").read(), re.M).group(1)
ROOT = tempfile.mkdtemp(prefix="trinity_full_py_")       # its own folder: two runs never collide
BAD_URL = "https://no-such-host-trinity.invalid/x.git"
PY = sys.executable
ENV = dict(os.environ, PYTHONIOENCODING="utf-8")
ENV.pop("TRINITY_CONFIG", None)
ENV["TRINITY_CLAUDE_USER_SETTINGS"] = os.path.join(ROOT, "no-user-settings.json")   # never read this computer's own Claude settings
for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

passed, failed, fails = 0, 0, []


def check(name, cond, detail=""):
    global passed, failed
    if cond:
        passed += 1
        print("PASS  " + name, flush=True)
    else:
        failed += 1
        fails.append(name)
        print("FAIL  %s  %s" % (name, str(detail)[:600]), flush=True)


def sh(cmd, cwd=None, env=None, timeout=300):
    p = subprocess.run(cmd, cwd=cwd, env=env or ENV, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, timeout=timeout)
    return [l.rstrip("\r") for l in p.stdout.decode("utf-8", "replace").split("\n") if l.strip()]


def trin(tool, *a, env=None, cwd=None):
    return sh([PY, os.path.join(tool, "trinity.py")] + list(a), env=env, cwd=cwd)


def G(repo, *a):
    subprocess.run(["git", "-C", repo, "-c", "user.name=t", "-c", "user.email=t@t"] + list(a),
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)


def gout(repo, *a):
    return subprocess.run(["git", "-C", repo, "-c", "core.quotepath=off"] + list(a), stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL).stdout.decode("utf-8", "replace").split()


def write(path, text, mode="w"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, mode, encoding="utf-8", newline="") as f:
        f.write(text)


def read(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.read()
    except OSError:
        return ""


def add_line(repo, f, text):
    """what another room does: get the newest copy, add one line, push"""
    G(repo, "pull", "-q", "--rebase", "origin", "main")
    write(os.path.join(repo, *f.split("/")), text + "\n", "a")
    G(repo, "add", "-A")
    G(repo, "commit", "-qm", "add")
    G(repo, "pull", "-q", "--rebase", "origin", "main")
    G(repo, "push", "-q", "origin", "HEAD:main")


def has(lines, s):
    return sum(1 for l in lines if s in l)


def rmtree(p):
    def onerr(fn, path, _):
        os.chmod(path, stat.S_IWRITE)
        fn(path)
    if os.path.exists(p):
        shutil.rmtree(p, onerror=onerr)


def new_remote(d):
    """bare remote + PC clone (local branch 'master' on purpose, remote branch 'main') + other clone"""
    subprocess.run(["git", "-c", "init.defaultBranch=master", "init", "-q", "--bare", os.path.join(d, "remote.git")])
    subprocess.run(["git", "clone", "-q", os.path.join(d, "remote.git"), os.path.join(d, "pc")], stderr=subprocess.DEVNULL)
    pc = os.path.join(d, "pc")
    G(pc, "symbolic-ref", "HEAD", "refs/heads/master")
    G(pc, "config", "user.name", "t")
    G(pc, "config", "user.email", "t@t")
    return pc


def finish_remote(d):
    pc = os.path.join(d, "pc")
    G(pc, "add", "-A")
    G(pc, "commit", "-qm", "init")
    G(pc, "push", "-q", "origin", "HEAD:main")
    G(pc, "branch", "-q", "-u", "origin/main")
    other = os.path.join(d, "other")
    subprocess.run(["git", "clone", "-q", "-b", "main", os.path.join(d, "remote.git"), other], stderr=subprocess.DEVNULL)
    G(other, "config", "user.name", "o")
    G(other, "config", "user.email", "o@o")
    return other


def copy_tool(dst):
    os.makedirs(dst, exist_ok=True)
    for n in os.listdir(TOOL):
        if n.endswith((".py", ".ps1", ".md")) or n == "trinity.example.json":
            shutil.copy(os.path.join(TOOL, n), dst)
    return dst


def kill_retries():
    """stop only the background re-checks started from THIS test's folder"""
    if IS_WIN:
        subprocess.run(["powershell", "-NoProfile", "-Command",
                        "Get-CimInstance Win32_Process -Filter \"Name like 'python%'\" | Where-Object { $_.CommandLine -like '*ROOT_DIR*retry*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }".replace("ROOT_DIR", ROOT)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        subprocess.run(["pkill", "-f", "%s.*retry" % ROOT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def wait_for_exit(p, sec):
    try:
        out, _ = p.communicate(timeout=sec)
    except subprocess.TimeoutExpired:
        p.kill()
        out, _ = p.communicate()
    return [l.rstrip("\r") for l in out.decode("utf-8", "replace").split("\n") if l.strip()]


# ------------------------------------------------------------------------------------------------
T = copy_tool(os.path.join(ROOT, "tool"))
pc = new_remote(ROOT)
write(os.path.join(pc, "memo", "통화메모.md"), "# 음성\n- 첫 줄\n")
write(os.path.join(pc, "memo", "duet.md"), "# 듀엣\n- 첫 줄\n")
write(os.path.join(pc, "memo", "worklog.md"), "# 작업\r\n- 첫 줄\r\n")      # Windows line ends on purpose
phone = finish_remote(ROOT)
cfg = os.path.join(T, "trinity.json")
print("Trinity VCD full test - Python %s on %s" % (sys.version.split()[0], sys.platform), flush=True)

print("== 1. 설치")
# 안내 낱말을 한국어로 확인하므로 언어를 정해 둔다(시험 컴퓨터가 영어여도 같게)
o = trin(T, "install", "--repo", pc, "--lang", "ko", "--sources", "voice=memo/통화메모.md,duet=memo/duet.md,db=memo/worklog.md")
o_first = o
first_settings = read(os.path.join(pc, ".claude", "settings.json"))   # checked in 10 (a later "git add -A" on a side branch moves it)
check("설치 성공(모두 OK)", has(o, "[!!]") == 0 and has(o, "test run of trinity-resume") == 1, " | ".join(o))
check("줄기 = 서버 main(PC는 master)", has(o, "branch main") == 1, " | ".join(o))
if IS_WIN:
    bad = [n for n in os.listdir(T) if n.endswith(".ps1") and not open(os.path.join(T, n), "rb").read(3) == b"\xef\xbb\xbf"]
    check("인코딩 BOM(윈도우 .ps1)", not bad, bad)
else:
    check("인코딩: 설정 파일 UTF-8로 읽힘", "통화메모" in read(cfg))
G(pc, "fetch", "-q", "origin")
tree = gout(pc, "ls-tree", "-r", "--name-only", "origin/main")
check("인수인계·답장 파일 GitHub에 올라감", "trinity/handoff.md" in tree and "trinity/replies.md" in tree, tree)
r0 = trin(T, "resume", "--lines", "1")
check("방금 만든 빈 바통·답장 파일은 '최신'으로 안 침",
      all("LATEST" not in l for l in r0 if l.startswith(("handoff ", "replies "))) and has(r0, "LATEST: continue") == 1, " | ".join(r0))
o2 = trin(T, "install", "--repo", pc)
check("두 번 설치해도 안전(설정 유지)", has(o2, "kept") == 1 and has(o2, "[!!]") == 0, " | ".join(o2))
o3 = trin(T, "install", "--repo", os.path.join(ROOT, "없는폴더"))
check("틀린 폴더 → 쉬운 오류", has(o3, "not a git repo") == 1, o3)
subprocess.run(["git", "init", "-q", os.path.join(ROOT, "noremote")])
o4 = trin(T, "install", "--repo", os.path.join(ROOT, "noremote"), "--force", "--config", os.path.join(ROOT, "x.json"))
check("GitHub 연결 없는 저장소 → 쉬운 오류", has(o4, "no 'origin'") == 1, o4)
shutil.copy(cfg, os.path.join(ROOT, "cfg_keep.json"))
o5 = trin(T, "install", "--repo", pc, "--force")
check("파일 자동 찾기", has(o5, "source(s)") == 1 and has(o5, "통화메모") >= 1, " | ".join(o5))
check("자동으로 고른 파일은 '확인해 달라'고 표시(직접 정하면 표시 없음)", has(o5, "[??] CHECK") == 1 and has(o, "[??]") == 0, " | ".join(o5))
shutil.copy(os.path.join(ROOT, "cfg_keep.json"), cfg)

print("== 2. 최신 찾기")
time.sleep(2)
add_line(phone, "memo/duet.md", "- 듀엣 새 줄")
r = trin(T, "resume", "--lines", "2")
check("듀엣에 쓰면 듀엣이 최신", sum(1 for l in r if l.startswith("duet ") and "LATEST: continue" in l) == 1, " | ".join(r))
check("끝줄 보임(한글 안 깨짐)", has(r, "듀엣 새 줄") >= 1)
time.sleep(61)
add_line(phone, "memo/통화메모.md", "- 음성 새 줄")
r = trin(T, "resume", "--lines", "2")
check("1분 넘게 뒤 음성에 쓰면 음성만 최신",
      sum(1 for l in r if l.startswith("voice ") and "LATEST: continue" in l) == 1 and has(r, "ALSO LATEST") == 0, " | ".join(r))
add_line(phone, "memo/duet.md", "- 듀엣 바로 뒤")
r = trin(T, "resume", "--lines", "1")
check("1분 안 두 곳 → '둘 다 확인'", has(r, "ALSO LATEST") == 1, " | ".join(r))
check("참고용 줄 있음", has(r, "참고용") == 1)
check("작업 폴더 안 건드림(읽기만)", gout(pc, "rev-parse", "HEAD") != gout(pc, "rev-parse", "origin/main"))

print("== 3. 인수인계")
h = trin(T, "handoff", "--room", "code", "--done", "한 일 A", "--next", "다음 B")
check("인수인계 올림", has(h, "handoff pushed") == 1, h)
G(phone, "pull", "-q", "origin", "main")
check("다른 쪽에서 보임", "한 일 A" in read(os.path.join(phone, "trinity", "handoff.md")))
r = trin(T, "resume", "--lines", "1")
check("인수인계가 최신으로", sum(1 for l in r if l.startswith("handoff ") and "LATEST" in l) == 1, " | ".join(r))
add_line(phone, "trinity/handoff.md", "- 휴대폰 쪽 동시 줄")
h = trin(T, "handoff", "--room", "code", "--done", "동시 PC 줄")
G(phone, "pull", "-q", "origin", "main")
hf = read(os.path.join(phone, "trinity", "handoff.md"))
check("동시에 올려도 두 줄 다 남음", hf.count("휴대폰 쪽 동시 줄") == 1 and hf.count("동시 PC 줄") == 1, h)
check("충돌 표시 없음", not any(l.startswith(("<<<<<<<", ">>>>>>>", "=======")) for l in hf.split("\n")))
check("PC 폴더 깨끗(되감기 중 아님)",
      not os.path.exists(os.path.join(pc, ".git", "rebase-merge")) and not os.path.exists(os.path.join(pc, ".git", "rebase-apply")))
h = trin(T, "handoff", "--room", "code", "--done", "첫 줄\n둘째 줄", "--next", "다음\r\n할 일")
G(phone, "pull", "-q", "origin", "main")
hf = read(os.path.join(phone, "trinity", "handoff.md"))
check("바통 글에 줄바꿈이 있어도 한 줄로", "done: 첫 줄 둘째 줄 | next: 다음 할 일" in hf and "\n둘째 줄" not in hf, h)
write(os.path.join(pc, "memo", "duet.md"), "- PC에서 고치는 중(커밋 안 함)\n", "a")
h = trin(T, "handoff", "--room", "code", "--done", "고치는 중 바통")
check("커밋 안 한 수정이 있어도, GitHub보다 뒤처지지 않았으면 바통 올라감", has(h, "handoff pushed") == 1, h)
add_line(phone, "memo/통화메모.md", "- 그사이 다른 방 줄")
h = trin(T, "handoff", "--room", "code", "--done", "뒤처진 때 바통")
check("뒤처졌는데 커밋 안 한 수정이 있으면 → 이유(어느 파일)를 말하고 PC에 둠", has(h, "못 올림") == 1 and has(h, "memo/duet.md") == 1, h)
G(pc, "checkout", "-q", "--", "memo/duet.md")
h = trin(T, "handoff", "--room", "code", "--done", "정리 뒤 바통")
G(phone, "pull", "-q", "origin", "main")
hf = read(os.path.join(phone, "trinity", "handoff.md"))
check("수정 정리 뒤엔 남겨 둔 바통까지 같이 올라감", hf.count("뒤처진 때 바통") == 1 and hf.count("정리 뒤 바통") == 1, h)
G(pc, "checkout", "-q", "-b", "feature")
write(os.path.join(pc, "memo", "feature.md"), "다른 가지 작업\n")
G(pc, "add", "-A"); G(pc, "commit", "-qm", "feature work")
before = open(os.path.join(pc, "trinity", "handoff.md"), encoding="utf-8").read()
h = trin(T, "handoff", "--room", "code", "--done", "가지 시험")
G(phone, "pull", "-q", "origin", "main")
check("다른 가지(feature)에서는 바통 안 올림 + 이유 표시",
      has(h, "바통 안 남김") == 1 and not os.path.exists(os.path.join(phone, "memo", "feature.md"))
      and open(os.path.join(pc, "trinity", "handoff.md"), encoding="utf-8").read() == before, h)
G(pc, "checkout", "-q", "master")

print("== 4. 감시")
w = subprocess.Popen([PY, os.path.join(T, "trinity.py"), "watch", "--interval", "3"], stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, env=ENV)
time.sleep(12)
G(phone, "pull", "-q", "--rebase", "origin", "main")
write(os.path.join(phone, "memo", "통화메모.md"), "- 보통 줄\n", "a")       # one push with all three lines
write(os.path.join(phone, "memo", "duet.md"), "! 급한 줄\n- 끝난 줄 (done)\n", "a")
G(phone, "add", "-A"); G(phone, "commit", "-qm", "u"); G(phone, "push", "-q", "origin", "HEAD:main")
wo = wait_for_exit(w, 60)
nf = [l for l in read(os.path.join(T, "inbox-new.txt")).split("\n") if l]
check("새 줄 받음", len(nf) >= 2, wo)
check("급한 줄 맨 위", bool(nf) and nf[0].startswith("[URGENT]"), nf)
check("끝난 줄 건너뜀", has(nf, "끝난 줄") == 0)
check("출처 표시", sum(1 for l in nf if l.startswith("[voice]")) >= 1)
w = subprocess.Popen([PY, os.path.join(T, "trinity.py"), "watch", "--interval", "3"], stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, env=ENV)
time.sleep(12)
trin(T, "handoff", "--room", "code", "--done", "내가 남긴 바통")
time.sleep(10)
check("감시: 이 컴퓨터가 남긴 바통엔 안 깨어남", w.poll() is None)
add_line(phone, "trinity/handoff.md", "- 2026-12-13 16:00 [cloud] done: 다른 방 바통")
wo = wait_for_exit(w, 60)
nf = read(os.path.join(T, "inbox-new.txt"))
check("감시: 다른 방이 남긴 바통은 받음", "[handoff]" in nf and "다른 방 바통" in nf and "내가 남긴 바통" not in nf, " | ".join(wo))
wo = trin(T, "watch", "--once")
check("감시 --once: 새 줄 없으면 바로 끝", has(wo, "TRINITY-NEW: 0") == 1, wo)
add_line(phone, "memo/통화메모.md", "- 한 번 보기 줄")
wo = trin(T, "watch", "--once")
check("감시 --once: 새 줄 있으면 받고 끝", has(wo, "한 번 보기 줄") == 1, wo)
s = time.time(); wo = trin(T, "watch", "--interval", "2", "--max-minutes", "1"); sec = time.time() - s
check("감시 --max-minutes: 정한 시간 뒤 멈춤", has(wo, "감시 끝") == 1 and 55 < sec < 80, "%.0f s %s" % (sec, wo))

print("== 5. 인터넷 끊김")
good = os.path.join(T, "resume-lastgood.txt")
hk = trin(T, "hook")
check("정상 때 방 열림 표시", has(hk, "TRINITY-RESUME") == 1 and os.path.isfile(good), " | ".join(hk))
G(pc, "remote", "set-url", "origin", BAD_URL)
s = time.time(); hk = trin(T, "hook"); sec = time.time() - s
check("끊김: 이유를 쉬운 말로", has(hk, "인터넷 연결이 안 됨") >= 1, " | ".join(hk))
check("끊김: 마지막 결과 시각과 함께 보여 줌", has(hk, "마지막으로") >= 1 and has(hk, "LATEST") >= 1)
check("끊김: 뒤에서 다시 확인 안내", has(hk, "다시 확인") >= 1)
check("끊김: 12초 안에 끝남", sec < 14, "%.1f s" % sec)
G(pc, "remote", "set-url", "origin", "https://someone:x@no-such-host-trinity.invalid/x.git")
r = trin(T, "resume", "--lines", "1")
check("주소에 사용자 이름이 있어도 진짜 서버 이름으로 판단", has(r, "no-such-host-trinity.invalid") >= 1 and has(r, "someone") == 0, r[:3])
G(pc, "remote", "set-url", "origin", BAD_URL)
time.sleep(3)
check("재확인 프로그램 켜짐", "RUNNING" in read(os.path.join(T, "retry-result.txt")))
G(pc, "remote", "set-url", "origin", os.path.join(ROOT, "remote.git"))
add_line(phone, "memo/worklog.md", "- 끊긴 동안 새 줄")
ok = False
for _ in range(20):
    time.sleep(5)
    if read(os.path.join(T, "retry-result.txt")).startswith("OK"):
        ok = True
        break
check("연결 돌아오면 저절로 최신으로", ok and "끊긴 동안 새 줄" in read(os.path.join(T, "resume.txt")), read(os.path.join(T, "retry-result.txt")))
G(pc, "remote", "set-url", "origin", BAD_URL)
trin(T, "retry", "--tries", "2", "--every", "1")
check("계속 안 되면 정해진 만큼만 하고 멈춤", read(os.path.join(T, "retry-result.txt")).startswith("FAILED"))
check("멈춘 뒤 잠금 파일 남지 않음", not os.path.exists(os.path.join(T, ".retry.lock")))
h = trin(T, "handoff", "--room", "code", "--done", "끊김 중 인수인계")
check("끊김 때 인수인계 → '못 올림' 솔직히", has(h, "못 올림") == 1, h)
G(pc, "remote", "set-url", "origin", os.path.join(ROOT, "remote.git"))
h = trin(T, "handoff", "--room", "code", "--done", "연결 뒤 인수인계")
G(phone, "pull", "-q", "origin", "main")
hf = read(os.path.join(phone, "trinity", "handoff.md"))
check("연결 뒤 못 올렸던 줄도 같이 올라감", hf.count("끊김 중 인수인계") == 1 and hf.count("연결 뒤 인수인계") == 1, h)
G(pc, "remote", "set-url", "origin", BAD_URL)
w = subprocess.Popen([PY, os.path.join(T, "trinity.py"), "watch", "--interval", "3"], stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, env=ENV)
time.sleep(10)
G(pc, "remote", "set-url", "origin", os.path.join(ROOT, "remote.git"))
time.sleep(40)
add_line(phone, "memo/통화메모.md", "- 재연결 뒤 줄")
wo = wait_for_exit(w, 60)
check("감시: 끊겨도 안 꺼지고 기다렸다가 받음",
      has(wo, "TRINITY-NEW") == 1 and "재연결 뒤 줄" in read(os.path.join(T, "inbox-new.txt")), " | ".join(wo))

print("== 6. 느림(시간 제한)")
# a real 'slow GitHub': a local server that accepts the connection and never answers
hang = socket.socket()
hang.bind(("127.0.0.1", 0))
hang.listen(5)
held = []
def _accept():
    while True:
        try:
            held.append(hang.accept()[0])
        except OSError:
            return
threading.Thread(target=_accept, daemon=True).start()
G(pc, "remote", "set-url", "origin", "http://127.0.0.1:%d/x.git" % hang.getsockname()[1])
s = time.time()
hk = trin(T, "hook")
sec = time.time() - s
G(pc, "remote", "set-url", "origin", os.path.join(ROOT, "remote.git"))
check("느리면 12초 안에 끊고 이유 표시", sec < 14 and has(hk, "넘음") >= 1, "%.1f s | %s" % (sec, " | ".join(hk)))
check("느려도 마지막 결과 보여 줌", has(hk, "LATEST") >= 1)
hang.close()
time.sleep(1)
kill_retries()

print("== 7. 방 하나만 / 클라우드방 + PC / 언어")


def setup(name, files):
    d = os.path.join(ROOT, name)
    os.makedirs(d)
    p = new_remote(d)
    for f in files:
        write(os.path.join(p, *f.split("/")), "- first\n")
    other = finish_remote(d)
    return d, p, other, copy_tool(os.path.join(d, "tool"))


d, p1, other, tool = setup("one", ["notes/voice.md"])
o = trin(tool, "install", "--repo", p1, "--sources", "voice=notes/voice.md")
check("방 하나(음성방만): 설치", has(o, "[!!]") == 0, " | ".join(o))
time.sleep(2)
add_line(other, "notes/voice.md", "- 음성방만 새 줄")
r = trin(tool, "resume", "--lines", "2")
check("방 하나: 음성방이 최신·새 줄 보임",
      sum(1 for l in r if l.startswith("voice ") and "LATEST" in l) == 1 and has(r, "음성방만 새 줄") >= 1, " | ".join(r))

d, p2, other, tool = setup("cloud", ["notes/cloud.md"])
o = trin(tool, "install", "--repo", p2)
check("클라우드방+PC: 설치(cloud 파일 자동으로 찾음)", has(o, "[!!]") == 0 and has(o, "cloud=notes/cloud.md") == 1, " | ".join(o))
time.sleep(2)
add_line(other, "notes/cloud.md", "- 클라우드방 결정 줄")
add_line(other, "trinity/handoff.md", "- 2026-12-13 15:00 [cloud] done: 클라우드에서 정함 | next: PC에서 실행")
r = trin(tool, "resume", "--lines", "2")
check("클라우드방+PC: 클라우드 바통이 최신으로 보임", has(r, "cloud] done") >= 1 and has(r, "LATEST") >= 1, " | ".join(r))
h = trin(tool, "handoff", "--room", "code", "--done", "PC에서 실행함")
G(other, "pull", "-q", "origin", "main")
check("클라우드방+PC: PC 바통이 클라우드 쪽에서 보임", "PC에서 실행함" in read(os.path.join(other, "trinity", "handoff.md")), h)

ccfg = os.path.join(tool, "trinity.json")
cj = json.loads(read(ccfg))
for lang, word in (("en", "no internet"), ("ja", "インターネット"), ("zh", "无法连接网络"), ("es", "sin internet")):
    cj["lang"] = lang
    write(ccfg, json.dumps(cj, ensure_ascii=False, indent=2))
    G(p2, "remote", "set-url", "origin", BAD_URL)
    trin(tool, "resume", "--lines", "1")
    G(p2, "remote", "set-url", "origin", os.path.join(d, "remote.git"))
    txt = read(os.path.join(tool, "resume.txt"))
    check("언어 %s: 끊김 안내가 그 언어로" % lang, word in txt, txt[:300])

print("== 8. 통합판(v1.1): 저장소 안 설정·클라우드방 흉내·줄바꿈·윈도우 옛 이름")
o = trin(tool, "install", "--repo", p2, "--share")
G(p2, "fetch", "-q", "origin")
tree = gout(p2, "ls-tree", "-r", "--name-only", "origin/main")
check("--share: 설정·프로그램이 저장소 trinity/ 에 올라감",
      has(o, "[!!]") == 0 and "trinity/config.json" in tree and "trinity/trinity.py" in tree, " | ".join(o))
shared = json.loads(read(os.path.join(p2, "trinity", "config.json")) or "{}")
check("--share: 저장소 설정에 이 컴퓨터 경로·알림 주소 없음", "repo" not in shared and "ntfyTopic" not in shared, shared)
attr_now = read(os.path.join(p2, ".git", "info", "attributes"))
check("--share: 합치기 설정은 기록 파일에만(프로그램·설정 파일엔 안 붙음)",
      "trinity/handoff.md merge=union" in attr_now and "trinity.py merge=union" not in attr_now and "config.json merge=union" not in attr_now, attr_now)
cloudroom = os.path.join(ROOT, "cloudroom")      # a fresh clone = what a cloud room (Linux) sees
subprocess.run(["git", "clone", "-q", "-b", "main", os.path.join(d, "remote.git"), cloudroom], stderr=subprocess.DEVNULL)
G(cloudroom, "config", "user.name", "c"); G(cloudroom, "config", "user.email", "c@c")
time.sleep(2)
add_line(other, "notes/cloud.md", "- 클라우드방 흉내 새 줄")
r = trin(os.path.join(cloudroom, "trinity"), "resume", "--lines", "2", cwd=cloudroom)
check("클라우드방: 설치 없이 저장소 설정만으로 최신 찾음",
      sum(1 for l in r if l.startswith("cloud ") and "LATEST" in l) == 1 and has(r, "흉내 새 줄") >= 1, " | ".join(r))
st = [l for l in sh(["git", "-C", cloudroom, "status", "--porcelain"]) if l.strip()]
check("클라우드방: 저장소 폴더 깨끗(기록은 .git 안)", not st and os.path.isfile(os.path.join(cloudroom, ".git", "trinity", "resume.txt")), st)
h = trin(os.path.join(cloudroom, "trinity"), "handoff", "--room", "cloud", "--done", "클라우드에서 바통", cwd=cloudroom)
r = trin(tool, "resume", "--lines", "3")
check("클라우드방 바통 → PC가 최신으로 봄", has(r, "클라우드에서 바통") >= 1 and sum(1 for l in r if l.startswith("handoff ") and "LATEST" in l) == 1,
      " | ".join(h + r))
time.sleep(2)
add_line(phone, "memo/worklog.md", "- 윈도우 줄바꿈 줄\r")     # file already uses CRLF
r = trin(T, "resume", "--lines", "5")
check("줄바꿈(CRLF) 섞인 파일도 깨끗이",
      not any("\r" in l for l in r) and has(r, "윈도우 줄바꿈 줄") >= 1 and sum(1 for l in r if l.startswith("db ") and "LATEST" in l) == 1, r)
o = trin(TOOL, "--version")
check("버전 표시", has(o, PROG_VERSION) == 1, o)
if IS_WIN:
    hk = sh(["powershell", "-NoProfile", "-File", os.path.join(T, "trinity-hook.ps1")])
    check("윈도우 옛 이름 trinity-hook.ps1 그대로 됨(한글 안 깨짐)", has(hk, "TRINITY-RESUME") == 1 and has(hk, "참고용") == 1, hk[:4])
    h = sh(["powershell", "-NoProfile", "-File", os.path.join(T, "trinity-handoff.ps1"), "-Room", "code", "-Done", "옛 이름 바통", "-Next", "다음"])
    G(phone, "pull", "-q", "origin", "main")
    check("윈도우 옛 이름 trinity-handoff.ps1 그대로 됨", "옛 이름 바통 | next: 다음" in read(os.path.join(phone, "trinity", "handoff.md")), h)

time.sleep(2)
add_line(phone, "memo/통화메모.md", "- 시계 맞는 방 줄")
time.sleep(2)
write(os.path.join(phone, "memo", "duet.md"), "- 시계가 3시간 늦은 방 줄\n", "a")
G(phone, "add", "-A")
old = time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(time.time() - 3 * 3600))
subprocess.run(["git", "-C", phone, "-c", "user.name=o", "-c", "user.email=o@o", "commit", "-qm", "late clock"],
               env=dict(ENV, GIT_AUTHOR_DATE=old, GIT_COMMITTER_DATE=old), stdout=subprocess.DEVNULL)
G(phone, "push", "-q", "origin", "HEAD:main")
r = trin(T, "resume", "--lines", "1")
check("시계가 틀린 방이 나중에 올려도 '최신'은 올린 순서로 + 시계 차이 안내",
      sum(1 for l in r if l.startswith("duet ") and "LATEST: continue" in l) == 1 and has(r, "컴퓨터마다 시계") == 1, " | ".join(r))
sp = os.path.join(p2, "trinity", "trinity.py")
write(sp, read(sp).replace('VERSION = "%s"' % PROG_VERSION, 'VERSION = "1.0.9"'))
G(p2, "commit", "-qam", "old shared copy"); G(p2, "pull", "-q", "--rebase", "origin", "main"); G(p2, "push", "-q", "origin", "HEAD:main")
r = trin(tool, "resume", "--lines", "1")
check("저장소에 둔 프로그램 사본이 다른 판이면 알려 줌",
      sum(1 for l in r if "v1.0.9" in l and ("v" + PROG_VERSION) in l and "install --share" in l) == 1, " | ".join(r))
r = trin(T, "resume", "--lines", "1")
check("사본이 없는 저장소에선 그 안내 없음", has(r, "trinity/trinity.py") == 0, " | ".join(r))

print("== 10. 매 턴 확인(inbox)·감시 한 개·훅 자동 등록 (v1.1.4)")


def inbox(sid, env=None):
    p = subprocess.run([PY, os.path.join(T, "trinity.py"), "inbox"], input=json.dumps({"session_id": sid}).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env or ENV, timeout=120)
    return [l.rstrip("\r") for l in p.stdout.decode("utf-8", "replace").split("\n") if l.strip()], p.returncode


inbox("old-room"); inbox("new-room")                       # two rooms are open
w = subprocess.Popen([PY, os.path.join(T, "trinity.py"), "watch", "--interval", "3"], stdout=subprocess.PIPE,
                     stderr=subprocess.STDOUT, env=ENV)     # the OLD room started the watch, the new room never did
time.sleep(8)
add_line(phone, "memo/duet.md", "- 듀엣 질문 17:45")
wo = wait_for_exit(w, 60)
check("옛 방이 켠 감시가 듀엣 줄을 잡음(깨어나는 건 그 방뿐)", has(wo, "듀엣 질문 17:45") >= 1, wo)
n, rc = inbox("new-room")
check("감시를 안 켠 새 방도 다음 턴에 듀엣 줄을 봄", has(n, "듀엣 질문 17:45") == 1 and has(n, "[duet]") == 1 and rc == 0, n)
duet_id = re.search(r"#[0-9a-f]{6}", next((l for l in n if "듀엣 질문 17:45" in l), "") or "")
check("확인1: 원문 줄마다 번호, '줄마다 답 한 줄' 안내", duet_id is not None and has(n, "[확인 1]") == 1 and has(n, "줄마다 답 한 줄") == 1, n)
n2 = inbox("new-room")[0]
check("확인1: 답 없는 줄은 다음 턴에 '⚠ 대답 없음'(새 줄로 또 나오지는 않음)",
      has(n2, "줄 대답 없음:") == 1 and has(n2, duet_id.group(0) + " 줄 대답 없음") == 1 and has(n2, "새로 남긴 줄") == 0, n2)
add_line(phone, "memo/duet.md", "- %s 이해함 / 했음" % duet_id.group(0))        # the answer, from another room
n3 = inbox("new-room")[0]
check("확인1: 번호 달린 답 한 줄이 생기면 그 줄은 목록에서 빠짐(답 줄 자체는 답을 요구하지 않음)",
      has(n3, "듀엣 질문") == 0 and has(n3, "대답 없") == 0 and has(n3, "이해함 / 했음") == 1 and has(n3, "[확인 1]") == 0, n3)
check("확인1: 답 줄만 온 다음 턴은 조용함", inbox("new-room")[0] == [])
check("방마다 따로 셈: 옛 방도 자기 턴에 봄", has(inbox("old-room")[0], "듀엣 질문 17:45") == 1)
trin(T, "handoff", "--room", "code", "--done", "이 컴퓨터 바통")
add_line(phone, "memo/통화메모.md", "! 급한 음성 줄")
n, _ = inbox("new-room")
check("이 컴퓨터가 쓴 줄은 빼고, 급한 줄은 표시", has(n, "이 컴퓨터 바통") == 0 and has(n, "[URGENT][voice]") == 1, n)
uid = re.search(r"#[0-9a-f]{6}", next((l for l in n if "급한 음성 줄" in l), "")).group(0)
stop = lambda room: subprocess.run([PY, os.path.join(T, "trinity.py"), "check"], input=json.dumps(
    {"session_id": room, "transcript_path": ""}).encode(), stdout=subprocess.PIPE, env=ENV, timeout=60).stdout.decode("utf-8", "replace")
sj = json.loads(stop("new-room") or "{}")
check("확인3: 답 없는 줄이 남으면 끝내기 전에 그 목록으로 돌려보냄", sj.get("decision") == "block" and uid in sj.get("reason", "")
      and "[확인 3]" in sj.get("reason", ""), sj)
check("확인3: 그 줄을 안 본 방은 막지 않음", stop("other-room-never-saw-it").strip() == "")
add_line(phone, "memo/통화메모.md", "- %s 이해함 / 못 함: 시험용" % uid)
inbox("new-room")
check("확인3: 답이 생기면 그냥 끝냄", stop("new-room").strip() == "")
s = time.time(); n, rc = inbox("new-room"); sec = time.time() - s
check("새 줄 없으면 아무것도 안 띄움·빠름(10초 안)", not n and rc == 0 and sec < 10, "%.1f s %s" % (sec, n))
if IS_WIN:
    add_line(phone, "memo/duet.md", "- 윈도우 포장 줄")
    pw = sh(["powershell", "-NoProfile", "-File", os.path.join(T, "trinity-inbox.ps1"), "-Session", "new-room"])
    check("윈도우 이름 trinity-inbox.ps1 도 됨(한글 안 깨짐)", has(pw, "윈도우 포장 줄") == 1, pw)
n, rc = inbox("x", env=dict(ENV, TRINITY_CONFIG=os.path.join(ROOT, "없는설정.json")))
check("설정이 없어도 턴을 막지 않음(조용히 끝)", rc == 0 and not n, n)

w1 = subprocess.Popen([PY, os.path.join(T, "trinity.py"), "watch", "--interval", "2"], stdout=subprocess.PIPE,
                      stderr=subprocess.STDOUT, env=ENV)
time.sleep(6)
w2 = subprocess.Popen([PY, os.path.join(T, "trinity.py"), "watch", "--interval", "2"], stdout=subprocess.PIPE,
                      stderr=subprocess.STDOUT, env=ENV)
o1 = wait_for_exit(w1, 30)
check("감시 한 개만: 옛 감시는 '넘겨받음'을 말하고 스스로 끝남", has(o1, "TRINITY-HANDOVER") == 1 and w2.poll() is None, o1)
time.sleep(4)
add_line(phone, "memo/통화메모.md", "- 넘겨받은 뒤 줄")
o2 = wait_for_exit(w2, 60)
check("새로 켠 감시가 줄을 받음", has(o2, "넘겨받은 뒤 줄") >= 1, o2)

hk = os.path.join(pc, ".claude", "settings.json")
hl = lambda h: " ".join([h["command"]] + list(h.get("args") or []))
cmds = lambda: [(ev, hl(h)) for ev, gs in json.loads(read(hk) or "{}").get("hooks", {}).items() for g in gs for h in g["hooks"]]
first = [(ev, hl(h)) for ev, gs in json.loads(first_settings or "{}").get("hooks", {}).items() for g in gs for h in g["hooks"]]
fh_ = [h for ev, gs in json.loads(first_settings or "{}").get("hooks", {}).items() for g in gs for h in g["hooks"]]
check("설치: 훅은 셸 없이(command=파이썬, args=[trinity.py, 명령]), 실패해도 일은 계속(onFailure continue)",
      len(fh_) == 4 and all(os.path.isfile(h["command"]) and isinstance(h.get("args"), list) and h["args"][0] == "-c" and h["args"][2].endswith("trinity.py")
                            and h.get("onFailure") == "continue" for h in fh_), fh_)
check("설치: 방 시작·매 턴 훅이 자동으로 들어감",
      sum(1 for e, c in first if e == "SessionStart" and c.endswith(" hook")) == 1
      and sum(1 for e, c in first if e == "UserPromptSubmit" and c.endswith(" inbox")) == 1,
      "%s | %s" % (first, " | ".join(l for l in o_first if "hook" in l.lower())))
write(hk, json.dumps({"permissions": {"allow": ["Bash(ls)"]},
                      "hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "echo hi"}]}]}}))
o = trin(T, "install", "--repo", pc)
o = trin(T, "install", "--repo", pc)                       # twice: no doubles
data = json.loads(read(hk) or "{}")
check("설치: 원래 설정·다른 훅은 그대로, Trinity 훅은 한 번만, 옛 파일 사본 남김",
      data.get("permissions") == {"allow": ["Bash(ls)"]} and ("SessionStart", "echo hi") in cmds()
      and sum(1 for e, c in cmds() if "trinity.py" in c) == 4 and os.path.isfile(hk + ".trinity-bak"), " | ".join(o))
os.remove(hk)
SD = tempfile.mkdtemp(prefix="roomstart_")                 # a path without the word in it: found by reading the script
starter = os.path.join(SD, "room_start.ps1")
write(starter, "# my room start\n& python C:/tools/trinity-vcd/trinity.py hook\n")
us = os.path.join(ROOT, "user_settings.json")
write(us, json.dumps({"hooks": {"SessionStart": [{"hooks": [{"type": "command", "command": "powershell -File %s" % starter}]}]}}))
o = trin(T, "install", "--repo", pc, env=dict(ENV, TRINITY_CLAUDE_USER_SETTINGS=us))
check("설치: 이미 시작 스크립트로 Trinity를 부르면 방 시작 훅은 안 겹침(매 턴 훅만 더함)",
      [e for e, c in cmds()] == ["UserPromptSubmit", "PreToolUse", "Stop"] and has(o, "already runs Trinity") == 1, " | ".join(o))

def guard(cmd, cwd):
    p = subprocess.run([PY, os.path.join(T, "trinity.py"), "guard"], input=json.dumps(
        {"tool_name": "PowerShell", "tool_input": {"command": cmd}, "cwd": cwd}).encode(), stdout=subprocess.PIPE, env=ENV, timeout=60)
    return p.stdout.decode("utf-8", "replace").strip()


check("설치: 올리기 전 질문·끝내기 전 점검 훅도 들어감(push 때만)",
      sum(1 for e, c in first if e == "PreToolUse" and c.endswith(" guard")) == 1 and sum(1 for e, c in first if e == "Stop" and c.endswith(" check")) == 1
      and '"matcher": "Bash|PowerShell"' in first_settings, first)
check("확인2: 기록 저장소(메모) push는 묻지 않음", guard("git push -q origin HEAD:main", pc) == "")
code = os.path.join(ROOT, "coderepo")
subprocess.run(["git", "clone", "-q", "-b", "main", os.path.join(ROOT, "remote.git"), code], stderr=subprocess.DEVNULL)
write(os.path.join(code, "app.py"), "print(1)\n")
G(code, "add", "-A"); G(code, "commit", "-qm", "앱 첫 화면 고침")
g = guard('cd "%s"; git add -A; git push origin main' % code, ROOT)
gj = json.loads(g or "{}").get("hookSpecificOutput", {})
check("확인2: 코드 push 전엔 사람에게 질문(무엇이 바뀌는지: 커밋·파일)",
      gj.get("permissionDecision") == "ask" and "앱 첫 화면 고침" in gj.get("permissionDecisionReason", "") and "app.py" in gj.get("permissionDecisionReason", ""), g)
check("확인2: push가 아닌 명령은 그냥 통과", guard("git status; git log -1", code) == "")
check("확인2: 시험으로만 올려 보는 push(--dry-run / -n)는 묻지 않음",
      guard('cd "%s"; git push --dry-run origin HEAD:refs/heads/zz-auth-check' % code, ROOT) == "" and guard("git push -n origin main", code) == "")
check("확인2: 진짜 push는 그 뒤에도 매번 물음", "ask" in guard("git push origin main", code))
fp, fpb = os.path.join(ROOT, "첫 push 저장소"), os.path.join(ROOT, "firstpush.git")
subprocess.run(["git", "init", "-q", "--bare", fpb]); subprocess.run(["git", "init", "-q", fp])
G(fp, "checkout", "-q", "-b", "main"); G(fp, "remote", "add", "origin", fpb)
write(os.path.join(fp, "src", "main.py"), "print(1)\n"); write(os.path.join(fp, "README.md"), "x\n")
G(fp, "add", "-A"); G(fp, "commit", "-qm", "처음 올리는 코드")
g1 = json.loads(guard("git push -u origin main", fp) or "{}").get("hookSpecificOutput", {}).get("permissionDecisionReason", "")
check("확인2 첫 push(업스트림 없음): 질문에 커밋에 든 파일 목록('바뀐 파일: -' 아님)",
      "src/main.py" in g1 and "README.md" in g1 and "처음 올리는 코드" in g1 and ": -)" not in g1, g1)
check("확인1: 방 열 때도 안내", has(trin(T, "hook"), "[확인 1]") == 1)

print("== 11. 윈도우·맥·리눅스 훅 실행 (셸 없이)")
# a folder with a space and Korean letters, like many real paths
WK = os.path.join(ROOT, "트리니티 시험 폴더")
os.makedirs(WK, exist_ok=True)
shutil.copyfile(os.path.join(T, "trinity.py"), os.path.join(WK, "trinity.py"))
rk = os.path.join(ROOT, "코드 저장소 2")
subprocess.run(["git", "clone", "-q", "-b", "main", os.path.join(ROOT, "remote.git"), rk], stderr=subprocess.DEVNULL)
hk2 = os.path.join(rk, ".claude", "settings.json")
# what 1.1.5 left: one shell line per hook (broken in PowerShell without Git Bash)
old = '"%s" "%s"' % (PY, os.path.join(WK, "trinity.py"))
write(hk2, json.dumps({"model": "x", "hooks": {
    "UserPromptSubmit": [{"hooks": [{"type": "command", "command": old + " inbox", "timeout": 20}]}],
    "PreToolUse": [{"matcher": "Bash|PowerShell", "hooks": [{"type": "command", "command": old + " guard", "timeout": 20}]},
                   {"matcher": "Bash", "hooks": [{"type": "command", "command": "echo mine"}]}],
    "Stop": [{"hooks": [{"type": "command", "command": old + " check", "timeout": 20}]}]}}, ensure_ascii=False))
if os.name == "nt":
    ps = subprocess.run(["powershell", "-NoProfile", "-Command", old + " guard"], stdin=subprocess.DEVNULL,
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    check("옛 한 줄 훅은 PowerShell에서 실제로 구문 오류(이번에 고친 문제 재현)",
          ps.returncode != 0 and b"UnexpectedToken" in ps.stderr, ps.stderr[-300:])
o = trin(WK, "install", "--repo", rk, "--lang", "ko", "--sources", "voice=memo/통화메모.md,duet=memo/duet.md,db=memo/worklog.md")
d2 = json.loads(read(hk2) or "{}")
hs2 = [(ev, h) for ev, gs in d2.get("hooks", {}).items() for g in gs for h in g["hooks"]]
tr2 = [(ev, h) for ev, h in hs2 if "trinity.py" in hl(h)]
check("설치 다시: 옛 한 줄 훅을 셸 없는 형식으로 바꿈(다른 훅·설정 그대로, 겹치지 않음)",
      len(tr2) == 4 and all(h.get("args") and h.get("onFailure") == "continue" and h["args"][3] in ("inbox", "guard", "check", "hook")
                            for ev, h in tr2)
      and ("PreToolUse", "echo mine") in [(ev, hl(h)) for ev, h in hs2] and d2.get("model") == "x"
      and has(o, "rewritten without a shell") == 1 and has(o, "hooks added") == 1, " | ".join(o) + str(hs2))

def run_hook(ev, payload):
    """Start the hook exactly as Claude Code does with args: no shell, program + argument list, JSON on stdin."""
    h = [h for e, h in tr2 if e == ev][0]
    p = subprocess.run([h["command"]] + h["args"], shell=False, input=json.dumps(payload).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=ENV, timeout=60)
    return p.returncode, p.stdout.decode("utf-8", "replace").strip()

pl = {"session_id": "s1", "cwd": rk, "transcript_path": ""}
results = {ev: run_hook(ev, dict(pl, **({"tool_name": "PowerShell", "tool_input": {"command": "git status"}} if ev == "PreToolUse" else {})))
           for ev in ("SessionStart", "UserPromptSubmit", "PreToolUse", "Stop")}
check("세 이벤트(+방 시작) 실제 호출: 공백·한글 경로, 셸 없이 실행, 종료 코드 0", all(r[0] == 0 for r in results.values()), results)
rc, out = run_hook("PreToolUse", dict(pl, cwd=code, tool_name="PowerShell", tool_input={"command": "git push origin main"}))
check("셸 없이 실행한 guard: push 전 질문이 나옴(종료 코드 0, JSON ask)",
      rc == 0 and json.loads(out or "{}").get("hookSpecificOutput", {}).get("permissionDecision") == "ask", (rc, out))
codes = []
for args in (["guard", "--no-such-option"], ["inbox", "--timeout", "x"], ["check", "--config", os.path.join(ROOT, "없는 설정.json")]):
    p = subprocess.run([PY, os.path.join(WK, "trinity.py")] + args, input=b"not json", stdout=subprocess.PIPE,
                       stderr=subprocess.PIPE, env=ENV, timeout=60)
    codes.append(p.returncode)
check("훅 명령은 잘못된 옵션·깨진 입력에도 종료 코드 0(2 = 막기가 절대 안 나옴)", codes == [0, 0, 0], codes)
raw_env = dict(os.environ, TRINITY_CLAUDE_USER_SETTINGS=ENV["TRINITY_CLAUDE_USER_SETTINGS"])
raw_env.pop("PYTHONIOENCODING", None); raw_env.pop("PYTHONUTF8", None)          # as Claude Code starts it: no UTF-8 setting
gone = []
for ev in ("SessionStart", "UserPromptSubmit", "PreToolUse", "Stop"):
    h = dict([x for x in tr2 if x[0] == ev][0][1])
    h["args"] = h["args"][:2] + [os.path.join(ROOT, "지워진 폴더", "trinity.py")] + h["args"][3:]
    p = subprocess.run([h["command"]] + h["args"], shell=False, input=b"{}", stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       env=raw_env, timeout=60)
    gone.append((ev, p.returncode, p.stdout.decode("utf-8", "replace").strip()[:60]))
check("trinity.py가 지워져도: 4 이벤트 모두 종료 코드 0(그냥 파이썬이면 2 = 막힘), 첫 줄에 '⚠ Trinity hook broken'",
      all(rc == 0 and out.startswith("⚠ Trinity hook broken") for _, rc, out in gone), gone)
p = subprocess.run([PY, os.path.join(ROOT, "지워진 폴더", "trinity.py"), "guard"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
check("(비교) 그냥 파이썬으로 부르면 종료 코드 2 = Claude Code에서 막힘 — 그래서 위 방식으로 부름", p.returncode == 2, p.returncode)
rc_ok = subprocess.run([h["command"]] + [x for x in tr2 if x[0] == "UserPromptSubmit"][0][1]["args"], input=json.dumps({"session_id": "enc"}).encode(),
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=raw_env, timeout=60)
check("UTF-8 설정 없이 시작해도(한글 출력) 종료 코드 0", rc_ok.returncode == 0, rc_ok.stderr[-300:])

# deliberately broken: the person must hear about it on the first line of the next turn
print("== 12. 일부러 망가뜨려 보기 (⚠ Trinity 훅 고장 알림)")
good_hk = read(hk)
check("고장 없으면 알림 없음", has(inbox("health")[0], "훅 고장") == 0)
d3 = json.loads(good_hk)
d3["hooks"]["Stop"][0]["hooks"][0]["args"][2] = os.path.join(ROOT, "옮겨진 폴더", "trinity.py")
d3["hooks"]["PreToolUse"][0]["hooks"][0] = {"type": "command", "command": '"%s" "%s" guard' % (PY, os.path.join(T, "trinity.py"))}
write(hk, json.dumps(d3, ensure_ascii=False))
n = inbox("health")[0]
check("훅이 부르는 파일이 없거나 옛 한 줄 형식이면: 첫 줄에 '⚠ Trinity 훅 고장'과 무엇이 문제인지",
      bool(n) and n[0].startswith("⚠ Trinity 훅 고장 2건") and has(n, "옮겨진 폴더") == 1 and has(n, "옛 한 줄 형식") == 1, n)
write(hk, good_hk)
subprocess.run([PY, os.path.join(T, "trinity.py"), "guard", "--no-such-option"], input=b"{}", stdout=subprocess.PIPE,
               stderr=subprocess.DEVNULL, env=ENV, timeout=60)
n = inbox("health")[0]
check("훅이 돌다 오류가 나면(명령은 안 막고) 다음 턴 첫 줄에 알림, 한 번 알린 뒤엔 조용",
      bool(n) and n[0].startswith("⚠ Trinity 훅 고장 1건") and has(n, "guard: ValueError") == 1 and has(inbox("health")[0], "훅 고장") == 0, n)
check("방 시작 훅에도 같은 알림", (lambda: (write(hk, json.dumps(d3, ensure_ascii=False)), has(trin(T, "hook", cwd=pc), "훅 고장"))[1])() == 1)
write(hk, good_hk)

print("== 9. 지우기")
attr = os.path.join(p2, ".git", "info", "attributes")
with open(attr, "w", encoding="utf-8-sig", newline="\r\n") as fh:      # what v1.0 (PowerShell) left: BOM + CRLF
    fh.write("# my own line\ntrinity/handoff.md merge=union\n")
u = trin(tool, "uninstall", "--shared")
left = [n for n in os.listdir(tool) if n.startswith((".seen_", ".state_")) or n in ("resume.txt", "resume-lastgood.txt")]
check("지우기: 이 컴퓨터 흔적(작은 기록 파일) 없어짐", has(u, "[!!]") == 0 and not left, u + left)
check("지우기: git 합치기 설정 줄 없어짐(옛 판 BOM 파일도)", "merge=union" not in read(attr) and "# my own line" in read(attr), read(attr))
G(p2, "fetch", "-q", "origin")
tree = gout(p2, "ls-tree", "-r", "--name-only", "origin/main")
check("지우기 --shared: 저장소의 trinity 설정·프로그램 지움",
      "trinity/config.json" not in tree and "trinity/trinity.py" not in tree, tree)
check("지우기: 기록(메모·바통)은 그대로", "notes/cloud.md" in tree and "trinity/handoff.md" in tree and has(u, "Kept") == 1, tree)
hk9 = os.path.join(p2, ".claude", "settings.json")
tr_hooks = lambda: [ev for ev, gs in json.loads(read(hk9) or "{}").get("hooks", {}).items() for g in gs for h in g["hooks"]
                    if "trinity.py" in hl(h)]
before9 = tr_hooks()
py_cmd = re.compile(r'"([^"]+)" "[^"]+trinity\.py" (?:uninstall --hooks|hook)')
full = [m.group(1) for l in u for m in [py_cmd.search(l)] if m]
check("지우기 안내: 사람이 칠 명령은 'python'이 아니라 파이썬 전체 경로(uninstall --hooks 포함)",
      bool(full) and all(os.path.isabs(x) and os.path.basename(x).lower().startswith("python") for x in full)
      and has(u, "uninstall --hooks") >= 1 and not any(re.search(r'(^|\s)python3? "', l) for l in u), u)
u2 = trin(tool, "uninstall", "--hooks")
check("지우기 --hooks(사람이 직접, AI 없이): 저장소 설정의 Trinity 훅 4개 빠짐, 지우기 전 파일 남김",
      sorted(before9) == ["PreToolUse", "SessionStart", "Stop", "UserPromptSubmit"] and tr_hooks() == []
      and has(u2, "removed the Trinity hooks") == 1 and os.path.isfile(hk9 + ".trinity-uninstall-bak") and has(u2, "[!!]") == 0,
      (before9, u2))
o9 = trin(tool, "install", "--repo", p2)
r9 = trin(tool, "resume", "--lines", "1")
full9 = [m.group(1) for l in o9 for m in [py_cmd.search(l)] if m]
check("지우기 뒤 다시 설치: 훅 4개 다시, [!!] 없음, 이어받기 됨, 안내 명령은 파이썬 전체 경로",
      sorted(tr_hooks()) == ["PreToolUse", "SessionStart", "Stop", "UserPromptSubmit"] and has(o9, "[!!]") == 0
      and has(r9, "LATEST") >= 1 and bool(full9) and all(os.path.isabs(x) for x in full9), (o9, r9))

kill_retries()
time.sleep(1)
rmtree(ROOT)
print("")
print("RESULT: %d PASS / %d FAIL" % (passed, failed))
if failed:
    print("FAILED: " + ", ".join(fails))
sys.exit(1 if failed else 0)
