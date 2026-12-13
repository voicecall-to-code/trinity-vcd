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

kill_retries()
time.sleep(1)
rmtree(ROOT)
print("")
print("RESULT: %d PASS / %d FAIL" % (passed, failed))
if failed:
    print("FAILED: " + ", ".join(fails))
sys.exit(1 if failed else 0)
