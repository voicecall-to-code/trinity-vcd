#!/usr/bin/env python3
"""Trinity VCD - Voice to Code and Duet.  One file for Windows, Mac and Linux.

Connects AI rooms (voice, chat, Duet, cloud, PC coding agent) through one git repo, so a new room
continues from wherever work happened last.

  python3 trinity.py resume                      where work happened last (LATEST) + its last lines
  python3 trinity.py handoff --room code --done "made X" [--next "check Y"]
  python3 trinity.py watch                       wait for new lines from other rooms
  python3 trinity.py hook                        safe room-start version of resume (never blocks)
  python3 trinity.py install --repo <folder>     set up (safe to run again)
  python3 trinity.py uninstall [--shared]        remove it again (your notes are kept)

Needs only Python 3.8+ (standard library) and git.   Add --verbose to any command to see every git call.
Privacy: the only network traffic is git talking to YOUR repo's own remote, plus an optional phone
notice (ntfy) that is OFF unless you set ntfyTopic. Nothing else is sent anywhere.
Safety: the repo is READ with "git fetch" + "git show" only (your folder is never pulled, stashed or
reset). The only files Trinity ever commits are its own handoff / replies (and, with --share, its config).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from datetime import datetime
from urllib.parse import urlsplit

VERSION = "1.1.3"
HERE = os.path.dirname(os.path.abspath(__file__))
IS_WIN = os.name == "nt"
SHARED_CONFIG = "trinity/config.json"   # optional config kept IN the repo, so every room reads the same settings

for _s in (sys.stdout, sys.stderr):
    try:
        _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

# ---------------------------------------------------------------- messages (ko / en / ja / zh / es; others fall back to English)
TEXT = {
    "ko": {
        "refOnly": "(참고용: 사용자가 새 일을 말하면 그게 먼저)",
        "liveWatch": "[실시간 연결] AI는 지금 이 명령을 뒤에서(백그라운드) 켜 두세요: {0}  · 새 줄이 오면 handoff로 '받음' 한 줄부터 남기고 처리한 뒤, 같은 명령을 다시 켜세요.",
        "noGit": "git 프로그램이 없음",
        "noRepo": "저장소 폴더를 못 찾음: {0}",
        "offline": "인터넷 연결이 안 됨 - {0} 에 연결할 수 없음",
        "slow": "GitHub 응답이 너무 느림({0}초 넘음)",
        "auth": "GitHub 로그인·권한 문제",
        "fetchFail": "GitHub에서 받아오기 실패",
        "cannotCheck": "[Trinity] 연결 안 됨: {0} - 최신 곳을 확인 못 함(짐작하지 말 것).",
        "usingOld": "[Trinity] 지금 연결 안 됨: {0} → 마지막으로 받아 둔 {1} 기준으로 보여 줌. 그 뒤 기록은 빠졌을 수 있음.",
        "notNow": "[Trinity] 지금 최신 확인 못 함: {0}",
        "lastGood": "[Trinity] 아래는 마지막으로 확인된 결과({0}) - 그 뒤 기록은 빠졌을 수 있음:",
        "retrying": "[Trinity] 뒤에서 계속 다시 확인 중(최대 3분). AI에게: 지난 작업·'최신 곳'을 말하기 전에 'trinity resume'을 다시 돌려 확인할 것. 안 되면 '최신 확인 못 함'이라고 말할 것.",
        "tooSlow": "시간이 {0}초를 넘음(GitHub가 느림)",
        "unknown": "알 수 없는 오류",
        "notPushed": "[Trinity] 못 올림(다른 곳과 동시에 올리는 중이거나 인터넷 문제) - PC에만 저장됨, 다음에 다시 올라감: {0}",
        "waitNet": "[Trinity] 연결 안 됨: {0} - 연결될 때까지 기다림",
        "netBack": "[Trinity] 연결됨 - 감시 시작",
        "retryOk": "OK {0} - 최신 확인됨(resume.txt)",
        "retryFail": "FAILED {0} - 3분 동안 연결 안 됨: {1}",
        "noticeOk": "Trinity: 연결 돌아옴, 최신 확인됨 {0}",
        "noticeFail": "Trinity: 3분 동안 GitHub 연결 안 됨 - 다음에 방 열 때 다시 확인 - {0}",
        "wrongBranch": "[Trinity] 바통 안 남김: 이 폴더는 지금 '{0}' 가지에서 작업 중(Trinity는 '{1}' 사용). 다른 작업이 섞여 올라가지 않게 멈춤 - '{1}'로 돌아온 뒤 다시.",
        "notPushedWhy": "[Trinity] 못 올림: {0} - PC에만 저장됨, 다음에 다시 올라감: {1}",
        "dirty": "이 폴더에 저장(커밋) 안 한 수정이 있어 GitHub 최신과 합칠 수 없음({0}) - 그 파일을 커밋하거나 되돌린 뒤 다시",
        "clockNote": "(참고: 컴퓨터마다 시계가 달라 시각 순서와 올린 순서가 다름 - 최신은 올린 순서로 정함)",
        "sharedOld": "[Trinity] 저장소의 trinity/trinity.py는 v{0}, 이 컴퓨터는 v{1} - 판이 다름: 새 판 쪽에서 install --share 다시",
        "rebaseFail": "GitHub 최신본과 자동으로 합치지 못함(같은 줄을 다르게 고침)",
        "watchEnd": "[Trinity] {0}분 동안 새 줄 없음 - 감시 끝",
    },
    "en": {
        "refOnly": "(reference only: if the user brings up something new, that comes first)",
        "liveWatch": "[live link] AI: start this now in the background: {0}  · when new lines arrive, leave a one-line 'received' handoff first, handle them, then start the same command again.",
        "noGit": "git is not installed",
        "noRepo": "repo folder not found: {0}",
        "offline": "no internet - cannot reach {0}",
        "slow": "GitHub is too slow (over {0} s)",
        "auth": "GitHub sign-in / permission problem",
        "fetchFail": "could not fetch from GitHub",
        "cannotCheck": "[Trinity] not connected: {0} - the latest place could not be checked (do not guess).",
        "usingOld": "[Trinity] not connected now: {0} -> showing the copy from {1}. Newer work may be missing.",
        "notNow": "[Trinity] could not check the latest place now: {0}",
        "lastGood": "[Trinity] last confirmed result ({0}) - newer work may be missing:",
        "retrying": "[Trinity] retrying in the background (up to 3 min). To the AI: before talking about past work or the 'latest place', run 'trinity resume' again; if it still fails, say the latest place could not be checked.",
        "tooSlow": "took more than {0} s (GitHub slow)",
        "unknown": "unknown error",
        "notPushed": "[Trinity] not pushed (another room pushing at the same time, or no internet) - saved on this computer, it goes up next time: {0}",
        "waitNet": "[Trinity] not connected: {0} - waiting for the connection",
        "netBack": "[Trinity] connected - watching",
        "retryOk": "OK {0} - latest place confirmed (resume.txt)",
        "retryFail": "FAILED {0} - no connection for 3 min: {1}",
        "noticeOk": "Trinity: back online, latest place confirmed {0}",
        "noticeFail": "Trinity: no GitHub connection for 3 min - will check again when a room opens - {0}",
        "wrongBranch": "[Trinity] no baton left: this folder is on branch '{0}' (Trinity uses '{1}'). Stopped so other work is not pushed by mistake - switch back to '{1}' and run again.",
        "notPushedWhy": "[Trinity] not pushed: {0} - saved on this computer, it goes up next time: {1}",
        "dirty": "this folder has changes that are not committed, so it cannot be merged with the newest GitHub copy ({0}) - commit or undo them, then run again",
        "clockNote": "(note: the computers' clocks differ, so time order and upload order disagree - LATEST follows the upload order)",
        "sharedOld": "[Trinity] the repo's trinity/trinity.py is v{0}, this computer has v{1} - versions differ: run install --share again from the newer one",
        "rebaseFail": "could not combine with the newest GitHub copy automatically (the same lines were changed differently)",
        "watchEnd": "[Trinity] no new lines for {0} min - stopped watching",
    },
    "ja": {
        "refOnly": "(参考用: ユーザーが新しい用件を言ったら、そちらが優先)",
        "liveWatch": "[リアルタイム連携] AI はこのコマンドを今バックグラウンドで起動してください: {0}  · 新しい行が来たら handoff で「受信」を一行残してから処理し、同じコマンドを再起動してください。",
        "noGit": "git がインストールされていません",
        "noRepo": "リポジトリのフォルダが見つかりません: {0}",
        "offline": "インターネットに接続できません - {0} に届きません",
        "slow": "GitHub の応答が遅すぎます({0}秒超)",
        "auth": "GitHub のログイン・権限の問題",
        "fetchFail": "GitHub から取得できませんでした",
        "cannotCheck": "[Trinity] 未接続: {0} - 最新の場所を確認できません(推測しないこと)。",
        "usingOld": "[Trinity] 現在未接続: {0} → 最後に取得した {1} 時点の内容を表示。その後の記録は抜けている可能性あり。",
        "notNow": "[Trinity] 今は最新を確認できません: {0}",
        "lastGood": "[Trinity] 以下は最後に確認できた結果({0}) - その後の記録は抜けている可能性あり:",
        "retrying": "[Trinity] バックグラウンドで再確認中(最大3分)。AIへ: 過去の作業や「最新の場所」を話す前に 'trinity resume' をもう一度実行して確認すること。だめなら「最新を確認できません」と言うこと。",
        "tooSlow": "{0}秒を超えました(GitHub が遅い)",
        "unknown": "不明なエラー",
        "notPushed": "[Trinity] アップロードできませんでした(他の部屋が同時に送信中か、ネット接続の問題) - このPCに保存済み、次回一緒に送られます: {0}",
        "waitNet": "[Trinity] 未接続: {0} - 接続を待っています",
        "netBack": "[Trinity] 接続しました - 監視を開始",
        "retryOk": "OK {0} - 最新を確認しました(resume.txt)",
        "retryFail": "FAILED {0} - 3分間接続できません: {1}",
        "noticeOk": "Trinity: 接続が戻り、最新を確認しました {0}",
        "noticeFail": "Trinity: 3分間 GitHub に接続できません - 次に部屋を開いたとき再確認 - {0}",
        "wrongBranch": "[Trinity] バトンを残しませんでした: このフォルダは今 '{0}' ブランチです(Trinity は '{1}' を使用)。他の作業が混ざって送られないよう停止 - '{1}' に戻ってから再実行してください。",
        "notPushedWhy": "[Trinity] アップロードできませんでした: {0} - このPCに保存済み、次回一緒に送られます: {1}",
        "dirty": "このフォルダにコミットしていない変更があり、GitHub の最新と合わせられません({0}) - コミットするか元に戻してから再実行",
        "clockNote": "(注: パソコンごとに時計がずれていて、時刻の順と送信順が違います - 最新は送信順で決めています)",
        "sharedOld": "[Trinity] リポジトリの trinity/trinity.py は v{0}、このPCは v{1} - 版が違います: 新しい方で install --share を再実行",
        "rebaseFail": "GitHub の最新版と自動で合わせられません(同じ行が別々に変更されています)",
        "watchEnd": "[Trinity] {0}分間新しい行なし - 監視を終了",
    },
    "zh": {
        "refOnly": "(仅供参考: 用户提出新的事情时, 以新的为先)",
        "liveWatch": "[实时连接] AI 请现在在后台运行这个命令: {0}  · 有新内容时先用 handoff 留一行“已收到”, 处理后再重新运行同一命令。",
        "noGit": "没有安装 git",
        "noRepo": "找不到仓库文件夹: {0}",
        "offline": "无法连接网络 - 连不上 {0}",
        "slow": "GitHub 响应太慢(超过 {0} 秒)",
        "auth": "GitHub 登录或权限问题",
        "fetchFail": "无法从 GitHub 获取",
        "cannotCheck": "[Trinity] 未连接: {0} - 无法确认最新位置(不要猜测)。",
        "usingOld": "[Trinity] 当前未连接: {0} → 显示最后获取的 {1} 的内容。之后的记录可能缺失。",
        "notNow": "[Trinity] 现在无法确认最新位置: {0}",
        "lastGood": "[Trinity] 以下是最后确认的结果({0}) - 之后的记录可能缺失:",
        "retrying": "[Trinity] 正在后台重新确认(最多 3 分钟)。给 AI: 在谈论之前的工作或「最新位置」之前, 请再运行一次 'trinity resume' 确认; 仍失败就说「无法确认最新位置」。",
        "tooSlow": "超过 {0} 秒(GitHub 太慢)",
        "unknown": "未知错误",
        "notPushed": "[Trinity] 未能上传(其他房间正在同时上传, 或网络问题) - 已保存在这台电脑, 下次会一起上传: {0}",
        "waitNet": "[Trinity] 未连接: {0} - 等待连接",
        "netBack": "[Trinity] 已连接 - 开始监视",
        "retryOk": "OK {0} - 已确认最新位置(resume.txt)",
        "retryFail": "FAILED {0} - 3 分钟内无法连接: {1}",
        "noticeOk": "Trinity: 网络已恢复, 已确认最新位置 {0}",
        "noticeFail": "Trinity: 3 分钟内无法连接 GitHub - 下次打开房间时再确认 - {0}",
        "wrongBranch": "[Trinity] 未留下接力: 此文件夹当前在 '{0}' 分支(Trinity 使用 '{1}')。为避免其他工作被误上传已停止 - 切回 '{1}' 后再运行。",
        "notPushedWhy": "[Trinity] 未能上传: {0} - 已保存在这台电脑, 下次会一起上传: {1}",
        "dirty": "此文件夹有未提交的修改, 无法与 GitHub 最新版本合并({0}) - 请提交或撤销后再运行",
        "clockNote": "(注意: 各电脑时钟不一致, 时间顺序与上传顺序不同 - 最新位置按上传顺序判断)",
        "sharedOld": "[Trinity] 仓库中的 trinity/trinity.py 是 v{0}, 这台电脑是 v{1} - 版本不同: 请在较新的一方再次运行 install --share",
        "rebaseFail": "无法与 GitHub 最新版本自动合并(同一行被改成了不同内容)",
        "watchEnd": "[Trinity] {0} 分钟内没有新内容 - 停止监视",
    },
    "es": {
        "refOnly": "(solo referencia: si el usuario trae algo nuevo, eso va primero)",
        "liveWatch": "[enlace en vivo] IA: inicia esto ahora en segundo plano: {0}  · cuando lleguen líneas nuevas, deja primero un handoff de una línea 'recibido', atiéndelas y vuelve a iniciar el mismo comando.",
        "noGit": "git no está instalado",
        "noRepo": "no se encuentra la carpeta del repositorio: {0}",
        "offline": "sin internet - no se puede llegar a {0}",
        "slow": "GitHub responde demasiado lento (más de {0} s)",
        "auth": "problema de inicio de sesión / permisos en GitHub",
        "fetchFail": "no se pudo descargar de GitHub",
        "cannotCheck": "[Trinity] sin conexión: {0} - no se pudo comprobar el último lugar (no adivinar).",
        "usingOld": "[Trinity] sin conexión ahora: {0} -> se muestra la copia de {1}. Puede faltar trabajo más reciente.",
        "notNow": "[Trinity] no se pudo comprobar el último lugar ahora: {0}",
        "lastGood": "[Trinity] último resultado confirmado ({0}) - puede faltar trabajo más reciente:",
        "retrying": "[Trinity] reintentando en segundo plano (hasta 3 min). Para la IA: antes de hablar del trabajo anterior o del 'último lugar', ejecuta 'trinity resume' de nuevo; si sigue fallando, di que no se pudo comprobar.",
        "tooSlow": "tardó más de {0} s (GitHub lento)",
        "unknown": "error desconocido",
        "notPushed": "[Trinity] no se subió (otra sala subiendo a la vez, o sin internet) - guardado en este equipo, se subirá la próxima vez: {0}",
        "waitNet": "[Trinity] sin conexión: {0} - esperando la conexión",
        "netBack": "[Trinity] conectado - vigilando",
        "retryOk": "OK {0} - último lugar confirmado (resume.txt)",
        "retryFail": "FAILED {0} - sin conexión durante 3 min: {1}",
        "noticeOk": "Trinity: conexión recuperada, último lugar confirmado {0}",
        "noticeFail": "Trinity: sin conexión a GitHub durante 3 min - se comprobará al abrir una sala - {0}",
        "wrongBranch": "[Trinity] no se dejó el relevo: esta carpeta está en la rama '{0}' (Trinity usa '{1}'). Se detuvo para no subir otro trabajo por error - vuelve a '{1}' y ejecuta de nuevo.",
        "notPushedWhy": "[Trinity] no se subió: {0} - guardado en este equipo, se subirá la próxima vez: {1}",
        "dirty": "esta carpeta tiene cambios sin confirmar (commit), no se puede combinar con la copia más nueva de GitHub ({0}) - confírmalos o deshazlos y vuelve a ejecutar",
        "clockNote": "(nota: los relojes de los equipos difieren; el orden por hora y el de subida no coinciden - LATEST sigue el orden de subida)",
        "sharedOld": "[Trinity] el trinity/trinity.py del repositorio es v{0} y este equipo tiene v{1} - versiones distintas: ejecuta install --share de nuevo desde la más nueva",
        "rebaseFail": "no se pudo combinar automáticamente con la copia más nueva de GitHub (las mismas líneas cambiaron de forma distinta)",
        "watchEnd": "[Trinity] sin líneas nuevas durante {0} min - se dejó de vigilar",
    },
}
LANG = "en"


def T(key, *a):
    s = TEXT.get(LANG, TEXT["en"]).get(key) or TEXT["en"][key]
    return s.format(*a) if a else s


def say(*lines):
    for l in lines:
        print(l, flush=True)


# ---------------------------------------------------------------- running programs (no console windows, no hangs)
NOWIN = {"creationflags": 0x08000000} if IS_WIN else {}            # CREATE_NO_WINDOW
# never wait for a password prompt; git messages in English so error reasons can be recognised
GIT_ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0", LANGUAGE="C", LC_MESSAGES="C")


def kill_tree(p, group):
    """Stop p and its children. Windows: taskkill /T. Mac / Linux: the process group, when p leads one."""
    try:
        if IS_WIN:
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, **NOWIN)
        elif group:
            os.killpg(p.pid, 9)
    except Exception:
        pass
    try:
        p.kill()
    except Exception:
        pass


def run(cmd, timeout=None, env=None, new_group=False):
    """Run a program; returns (exit code, stdout, stderr). Output goes to temp files, so a child that
    leaves a helper running can never make us hang. On timeout the program is stopped; with new_group
    (used only for the outermost call, the hook's 'resume') everything it started is stopped too."""
    with tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fe:
        try:
            p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=fo, stderr=fe, env=env or GIT_ENV,
                                 start_new_session=new_group and not IS_WIN, **NOWIN)
        except OSError as e:
            return 127, "", str(e)
        try:
            rc = p.wait(timeout)
        except subprocess.TimeoutExpired:
            kill_tree(p, new_group)
            if debug_on():
                print("[debug] %s -> timeout after %s s" % (" ".join(cmd), timeout), file=sys.stderr, flush=True)
            return -9, "", "timeout"
        fo.seek(0)
        fe.seek(0)
        out, err = fo.read().decode("utf-8", "replace"), fe.read().decode("utf-8", "replace")
        if debug_on():
            print("[debug] %s -> %s %s" % (" ".join(cmd), rc, err.strip()[:300]), file=sys.stderr, flush=True)
        return rc, out, err


def debug_on():
    """--verbose (or TRINITY_DEBUG=1): show every git call and its error on stderr, to find out why something fails."""
    return os.environ.get("TRINITY_DEBUG", "") not in ("", "0")


def git(repo, *args, timeout=None):
    return run(["git", "-C", repo, "-c", "core.quotepath=off"] + list(args), timeout=timeout)


def lines_of(text):
    ls = [l.rstrip("\r") for l in text.split("\n")]
    if ls and ls[-1] == "":
        ls.pop()
    return ls


def write_lines(path, lines):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("".join(l + "\n" for l in lines))


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


# ---------------------------------------------------------------- config
class TrinityError(Exception):
    pass


DEFAULTS = {"branch": "main", "handoff": "trinity/handoff.md", "replies": "trinity/replies.md",
            "doneMark": "(done)", "urgentPrefixes": ["!"], "ntfyTopic": "", "lang": "en"}


def load_json(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def git_top(path):
    rc, out, _ = git(path, "rev-parse", "--show-toplevel")
    return os.path.normpath(out.strip()) if rc == 0 and out.strip() else None


def repo_path(repo, rel):
    return os.path.join(repo, *rel.split("/"))


def read_config(path=None):
    """trinity.json next to this file (this computer) wins over trinity/config.json in the repo (shared).
    With no trinity.json, the repo is the git folder this file (or the current folder) is in."""
    global LANG
    p = path or os.environ.get("TRINITY_CONFIG") or os.path.join(HERE, "trinity.json")
    local = None
    if os.path.isfile(p):
        local = load_json(p)
    elif path:
        raise TrinityError("config not found: %s (run: trinity.py install --repo <folder>)" % path)
    repo = (local or {}).get("repo")
    if not repo:
        for start in (HERE, os.getcwd()):
            top = git_top(start)
            if top and os.path.isfile(repo_path(top, SHARED_CONFIG)):
                repo = top
                break
    if not repo:
        raise TrinityError("config not found (run: trinity.py install --repo <folder>)")
    c = dict(DEFAULTS)
    shared = repo_path(repo, SHARED_CONFIG)
    if os.path.isfile(shared):
        try:
            # never from the shared file: this computer's path, where notices go, which local folder to use
            c.update({k: v for k, v in load_json(shared).items() if k not in ("repo", "ntfyTopic", "ntfyServer", "stateDir")})
        except ValueError:
            pass
    if local:
        c.update(local)
    c["repo"] = repo
    if not c.get("sources"):
        raise TrinityError("no sources in the config (run: trinity.py install --repo <folder>)")
    if c.get("lang") in TEXT:
        LANG = c["lang"]
    return c


def state_dir(c):
    """Small per-computer files (last check, last result). Next to this file, unless this file lives
    inside the repo (cloud rooms): then inside .git, so the repo folder stays clean."""
    d = c.get("stateDir") or HERE
    try:
        r = os.path.realpath(c["repo"])
        if not c.get("stateDir") and os.path.commonpath([os.path.realpath(HERE), r]) == r:
            rc, out, _ = git(c["repo"], "rev-parse", "--absolute-git-dir")
            if rc == 0 and out.strip():
                d = os.path.join(out.strip(), "trinity")
    except ValueError:      # different drives
        pass
    os.makedirs(d, exist_ok=True)
    return d


def state_path(c, key, prefix=".seen_"):
    h = hashlib.md5(("%s|%s" % (c["repo"], key)).encode("utf-8")).hexdigest().upper()[:12]
    return os.path.join(state_dir(c), "%s%s.txt" % (prefix, h))


# ---------------------------------------------------------------- reading the repo
def remote_host(url):
    """Server name of a git remote address, or None for a local path.
    https://user:pw@github.com/o/r.git and git@github.com:o/r.git -> github.com; C:/x and /srv/x.git -> None"""
    url = (url or "").strip()
    if "://" in url:
        return urlsplit(url).hostname if not url.startswith("file:") else None
    m = re.match(r"^(?:[^@/]+@)?([^:/]+):", url)
    return m.group(1) if m and len(m.group(1)) > 1 else None      # "C:" is a Windows drive, not a host


def _resolves(host, wait):
    box = []
    def look():
        try:
            socket.getaddrinfo(host, 443)
            box.append(True)
        except Exception:
            box.append(False)
    t = threading.Thread(target=look, daemon=True)
    t.start()
    t.join(wait)
    return bool(box and box[0])


def update_remote(c, timeout=8):
    """git fetch with a time limit. Returns "" when it worked, otherwise why not, in plain words."""
    if not shutil.which("git"):
        return T("noGit")
    if not os.path.exists(os.path.join(c["repo"], ".git")):
        return T("noRepo", c["repo"])
    start = time.time()
    url = git(c["repo"], "remote", "get-url", "origin")[1].strip()
    host = remote_host(url)
    proxied = url.startswith("http") and any(os.environ.get(v) for v in
                                             ("HTTPS_PROXY", "https_proxy", "HTTP_PROXY", "http_proxy", "ALL_PROXY", "all_proxy"))
    if host and not proxied and not _resolves(host, min(3.0, timeout / 2.0)):   # quick, clear "no internet"
        return T("offline", host)
    left = max(2, int(round(timeout - (time.time() - start))))
    rc, _, err = git(c["repo"], "-c", "http.lowSpeedLimit=1", "-c", "http.lowSpeedTime=%d" % max(5, timeout),
                     "fetch", "-q", "origin", c["branch"], timeout=left)
    if rc == -9:
        return T("slow", timeout)
    if rc != 0:
        e = (lines_of(err) or [""])[0]
        why = T("auth") if re.search(r"Authentication|403|401|denied", e) else T("fetchFail")
        return "%s (%s)" % (why, e) if e else why
    write_text(state_path(c, "last-fetch", ".state_"), datetime.now().strftime("%Y-%m-%d %H:%M") + "\n")
    return ""


def last_fetch(c):
    if not os.path.exists(os.path.join(c["repo"], ".git")):
        return None
    f = state_path(c, "last-fetch", ".state_")
    try:
        with open(f, encoding="utf-8-sig", errors="replace") as fh:
            return datetime.strptime(fh.readline().strip(), "%Y-%m-%d %H:%M")
    except (OSError, ValueError):
        return None


def read_file(c, f):
    rc, out, _ = git(c["repo"], "show", "origin/%s:%s" % (c["branch"], f))
    return lines_of(out) if rc == 0 else []


def last_change(c, f):
    rc, out, _ = git(c["repo"], "log", "-1", "--format=%cI", "origin/" + c["branch"], "--", f)
    if rc != 0 or not out.strip():
        return None
    try:
        return iso_local(out)
    except ValueError:
        return None


def iso_local(s):
    """git's ISO time -> local time. git writes UTC as 'Z', which Python before 3.11 cannot read."""
    s = s.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    return datetime.fromisoformat(s).astimezone().replace(tzinfo=None)


def history_order(c, files):
    """Upload order of each file's last change: 0 = newest. It follows the server's history (first parent),
    not the clocks of the computers that wrote the commits. Returns ({file: rank}, {file: time})."""
    # the newest 2000 changes are plenty; a file not changed in them falls back to its own time
    rc, out, _ = git(c["repo"], "log", "--first-parent", "--diff-merges=first-parent", "-n", "2000", "--format=@%cI",
                     "--name-only", "origin/" + c["branch"], "--", *files)
    if rc != 0:      # older git without --diff-merges
        rc, out, _ = git(c["repo"], "log", "--first-parent", "-n", "2000", "--format=@%cI", "--name-only",
                         "origin/" + c["branch"], "--", *files)
    rank, when, i, cur = {}, {}, -1, None
    for l in lines_of(out):
        if l.startswith("@"):
            i += 1
            try:
                cur = iso_local(l[1:])
            except ValueError:
                cur = None
        elif l.strip() and l.strip() not in rank:
            rank[l.strip()], when[l.strip()] = i, cur
    return rank, when


def new_lines(c, src, skip=()):
    """New, not-done lines of one source since the last check, labelled "[name] ..." (urgent ones first,
    "[URGENT][name] ..."). The first call only remembers where the file is now. Lines in skip are left out."""
    st = state_path(c, src["file"])
    lines = read_file(c, src["file"])
    seen = None
    try:
        with open(st, encoding="utf-8-sig", errors="replace") as fh:
            seen = int(fh.read().strip() or 0)
    except (OSError, ValueError):
        pass
    write_text(st, "%d\n" % len(lines))
    if seen is None or len(lines) <= seen:
        return []
    new = [l for l in lines[seen:] if l.strip() and not l.startswith("#") and c["doneMark"] not in l and l not in skip]
    prefixes = ["!", "URGENT"] + [p for p in (c.get("urgentPrefixes") or []) if p]
    urgent = lambda l: any(l.lstrip("- *").startswith(p) for p in prefixes)
    return (["[URGENT][%s] %s" % (src["name"], l) for l in new if urgent(l)] +
            ["[%s] %s" % (src["name"], l) for l in new if not urgent(l)])


# ---------------------------------------------------------------- writing the repo
def set_union_merge(c, files):
    """The logs are append-only, so two rooms adding a line at once is no real conflict: git's built-in
    'union' merge keeps both. Set only in this computer's .git/info/attributes (never committed)."""
    rc, out, _ = git(c["repo"], "rev-parse", "--git-path", "info/attributes")
    attr = out.strip() if rc == 0 and out.strip() else os.path.join(".git", "info", "attributes")
    if not os.path.isabs(attr):
        attr = os.path.join(c["repo"], attr)
    os.makedirs(os.path.dirname(attr), exist_ok=True)
    have = []
    if os.path.isfile(attr):
        with open(attr, encoding="utf-8-sig", errors="replace") as fh:
            have = [l.strip().lstrip("﻿") for l in fh]
    with open(attr, "a", encoding="utf-8", newline="\n") as fh:
        for f in files:
            if "%s merge=union" % f not in have:
                fh.write("%s merge=union\n" % f)


def on_branch(c):
    """True when this folder is on the configured branch, or on a local branch that tracks it.
    Anywhere else (a feature branch, a detached HEAD) Trinity must not push, or other work would go up too."""
    head = git(c["repo"], "rev-parse", "--abbrev-ref", "HEAD")[1].strip()
    up = git(c["repo"], "rev-parse", "--abbrev-ref", "@{upstream}")[1].strip()
    return head == c["branch"] or up == "origin/" + c["branch"]


def current_branch(c):
    return git(c["repo"], "rev-parse", "--abbrev-ref", "HEAD")[1].strip() or "?"


def publish(c, files, message):
    """Commit + push only the given files: pull --rebase, push, up to 3 tries. Never stash or reset.
    If a rebase stops, 'rebase --abort' puts the folder back as it was (our commit stays).
    Returns (pushed, why not). Pushes nothing when not on the configured branch or when the commit fails."""
    r, b, why = c["repo"], c["branch"], ""
    if not on_branch(c):
        return False, T("wrongBranch", current_branch(c), b)
    set_union_merge(c, [f for f in files if f in (c["handoff"], c["replies"])])   # logs only, never code / config
    for f in files:
        if os.path.exists(repo_path(r, f)):
            git(r, "add", "--", f)
    rc, _, err = git(r, "commit", "-q", "-m", message, "--", *files)
    if rc != 0:
        return False, (lines_of(err) or [T("unknown")])[0]
    _, gd, _ = git(r, "rev-parse", "--absolute-git-dir")
    for i in (1, 2, 3):
        if i > 1:
            time.sleep(2 * i)
        rc, _, err = git(r, "fetch", "-q", "origin", b, timeout=90)
        if rc != 0:
            why = "%s (%s)" % (T("fetchFail"), (lines_of(err) or ["?"])[0]) if rc != -9 else T("slow", 90)
            continue
        # behind the server? then our commit must go on top of the newest copy first
        if git(r, "merge-base", "--is-ancestor", "origin/" + b, "HEAD")[0] != 0:
            dirty = [l[3:] for l in lines_of(git(r, "status", "--porcelain", "--untracked-files=no")[1]) if l.strip()]
            if dirty:      # git refuses to rebase over uncommitted changes, and Trinity never stashes them
                return False, T("dirty", ", ".join(dirty[:3]) + (" ..." if len(dirty) > 3 else ""))
            rc, _, _ = git(r, "-c", "rebase.autoStash=false", "rebase", "-q", "origin/" + b, timeout=90)
            if rc != 0:
                for d in ("rebase-merge", "rebase-apply"):
                    if gd.strip() and os.path.exists(os.path.join(gd.strip(), d)):
                        git(r, "rebase", "--abort")
                why = T("rebaseFail")
                continue
        rc, _, err = git(r, "push", "-q", "origin", "HEAD:" + b, timeout=90)
        if rc == 0:
            return True, ""
        why = (lines_of(err) or [T("unknown")])[0]
    return False, why


def append_line(path, line):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    lead = ""
    if os.path.isfile(path) and os.path.getsize(path) > 0:
        with open(path, "rb") as fh:
            fh.seek(-1, 2)
            if fh.read(1) != b"\n":
                lead = "\n"
    with open(path, "a", encoding="utf-8", newline="\n") as fh:
        fh.write(lead + line + "\n")


# ---------------------------------------------------------------- misc
def notice(c, text):
    """Optional phone notice through ntfy (https://ntfy.sh): OFF unless ntfyTopic is set.
    Use a long random topic: anyone who knows it can read."""
    if not c.get("ntfyTopic"):
        return
    if len(c["ntfyTopic"]) < 20:
        print("[Trinity] ntfyTopic is short - anyone who guesses it can read your notices. Use 20+ random characters.",
              file=sys.stderr)
    from urllib import request
    url = "%s/%s" % ((c.get("ntfyServer") or "https://ntfy.sh").rstrip("/"), c["ntfyTopic"])
    try:
        request.urlopen(request.Request(url, data=text.encode("utf-8"), method="POST",
                                        headers={"Content-Type": "text/plain; charset=utf-8"}), timeout=20).read()
    except Exception as e:
        print("notice not sent: %s" % e, file=sys.stderr)


def start_retry(config):
    """Start 'retry' in the background, detached (only one copy runs; see the lock)."""
    cmd = [sys.executable, os.path.abspath(__file__), "retry"] + (["--config", config] if config else [])
    kw = dict(stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)
    if IS_WIN:
        base = 0x08000000 | 0x00000200          # CREATE_NO_WINDOW | CREATE_NEW_PROCESS_GROUP
        for flags in (base | 0x01000000, base):  # try CREATE_BREAKAWAY_FROM_JOB first (outlives the hook)
            try:
                subprocess.Popen(cmd, creationflags=flags, **kw)
                return
            except OSError:
                continue
    else:
        try:
            subprocess.Popen(cmd, start_new_session=True, **kw)
        except OSError:
            pass


def lang_of_computer():
    code = ""
    if IS_WIN:
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(85)
            if ctypes.windll.kernel32.GetUserDefaultLocaleName(buf, 85):
                code = buf.value
        except Exception:
            pass
    if not code:
        code = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
        if not code and sys.platform == "darwin":
            _, out, _ = run(["defaults", "read", "-g", "AppleLocale"], timeout=5)
            code = out.strip()
    code = code[:2].lower()
    return code if code in TEXT else "en"


# ---------------------------------------------------------------- commands
def cmd_resume(a):
    c = read_config(a.config)
    warn = ""
    why = "" if a.no_fetch else update_remote(c, a.timeout)
    if why:
        last = last_fetch(c)
        if not last:
            say(T("cannotCheck", why))
            return 2
        warn = T("usingOld", why, last.strftime("%m-%d %H:%M"))
    say(*resume_report(c, a.lines, warn))
    return 0


def resume_report(c, n, warn=""):
    """Every place sorted by its last change on the server; the newest is LATEST (others within 1 minute: ALSO LATEST)."""
    places = [(s["name"], s["file"]) for s in c["sources"]] + [("handoff", c["handoff"]), ("replies", c["replies"])]
    rank, times = history_order(c, [f for _, f in places])
    cache = {}
    def content(f):                        # each file is read from git once per report
        if f not in cache:
            cache[f] = read_file(c, f)
        return cache[f]
    def when(nm, f):
        # a handoff / replies log with no entries yet (just created) is not a place where work happened
        if nm in ("handoff", "replies") and not any(l.strip() and not l.startswith("#") for l in content(f)):
            return None
        return times[f] if f in times else last_change(c, f)
    rows = [(nm, f, when(nm, f)) for nm, f in places]
    # upload order on the server, not the computers' clocks (a room whose clock is wrong cannot jump ahead);
    # files not changed in the newest 2000 commits come after, by time; never-changed ones last
    rows.sort(key=lambda r: (2, 0) if not r[2] else (0, rank[r[1]]) if r[1] in rank else (1, -r[2].timestamp()))
    dated = [r[2] for r in rows if r[2]]
    top_when = dated[0] if dated else None
    out = ["TRINITY-RESUME v%s  (origin/%s, checked %s)" % (VERSION, c["branch"], datetime.now().strftime("%Y-%m-%d %H:%M"))]
    if warn:
        out.append(warn)
    out.append(T("refOnly"))
    if top_when and any((w - top_when).total_seconds() > 120 for w in dated[1:]):
        out.append(T("clockNote"))
    out += shared_copy_note(c)
    for i, (name, f, when) in enumerate(rows):
        w = when.strftime("%Y-%m-%d %H:%M:%S") if when else "never"
        tag = ""
        if when and i == 0:
            tag = "  <== LATEST: continue from here"
        elif when and abs((top_when - when).total_seconds()) <= 60:
            tag = "  <== ALSO LATEST (within 1 minute) - check both"
        out.append("%-8s %s  %s%s" % (name, w, f, tag))
    h = [l for l in content(c["handoff"]) if l.strip() and not l.startswith("#")]
    out += ["", "--- last handoff entries (%s) ---" % c["handoff"]]
    out += h[-n:] if h else ["(none yet)"]
    top = next((r for r in rows if r[2] and r[0] != "handoff"), None)
    if top:
        out += ["", "--- tail of latest place: %s (%s) ---" % (top[0], top[1])]
        out += [l for l in content(top[1]) if l.strip()][-n:]
    write_lines(os.path.join(state_dir(c), "resume.txt"), out)
    return out


def shared_copy_note(c):
    """When the repo holds a shared copy (trinity/trinity.py, for cloud rooms) of another version, say so."""
    if os.path.realpath(HERE) == os.path.realpath(repo_path(c["repo"], "trinity")):
        return []          # this IS the shared copy
    # only the VERSION line is read (git grep), not the whole 50 KB file
    out = git(c["repo"], "grep", "-h", "-m", "1", "^VERSION = ", "origin/" + c["branch"], "--", "trinity/trinity.py")[1]
    m = re.match(r'^VERSION = "([\d.]+)"', out.strip())
    if m and m.group(1) != VERSION:
        return [T("sharedOld", m.group(1), VERSION)]
    return []


def one_line(s):
    """One baton = one line, even if the text had line breaks or tabs."""
    return " ".join((s or "").split())


def own_batons_path(c):
    return state_path(c, "own-batons", ".state_")


def cmd_handoff(a):
    c = read_config(a.config)
    if not on_branch(c):                     # check BEFORE writing anything
        say(T("wrongBranch", current_branch(c), c["branch"]))
        return 1
    room, done, nxt = one_line(a.room) or "room", one_line(a.done), one_line(a.next)
    line = "- %s [%s] done: %s" % (datetime.now().strftime("%Y-%m-%d %H:%M"), room, done)
    if nxt:
        line += " | next: " + nxt
    path = repo_path(c["repo"], c["handoff"])
    if not os.path.isfile(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        write_lines(path, ["# Trinity VCD handoff log (newest at bottom)", ""])
    append_line(path, line)
    append_line(own_batons_path(c), line)                  # so 'watch' on this computer does not wake up for its own baton
    pushed, why = publish(c, [c["handoff"]], "trinity handoff: " + room)
    if pushed:
        notice(c, "[%s] %s" % (room, done))
        say("handoff pushed: " + line)
        return 0
    say(T("notPushedWhy", why, line) if why else T("notPushed", line))
    return 1


def cmd_watch(a):
    """Wait until another room adds lines (notes, batons, replies), print them and stop.
    --once: look one time and stop.  --max-minutes: give up after that long (exit 3)."""
    c = read_config(a.config)
    end = time.time() + a.max_minutes * 60 if a.max_minutes else None
    over = lambda: end is not None and time.time() >= end
    said = False
    while True:
        why = update_remote(c)
        if not why:
            break
        if a.once or not shutil.which("git") or not os.path.exists(os.path.join(c["repo"], ".git")):
            say(T("waitNet", why))
            return 2
        if not said:
            say(T("waitNet", why))
            said = True
        if over():
            say(T("watchEnd", a.max_minutes))
            return 3
        time.sleep(min(a.interval, 30))
    if said:
        say(T("netBack"))
    # notes files + other rooms' batons and replies
    watched = list(c["sources"]) + [{"name": "handoff", "file": c["handoff"]}, {"name": "replies", "file": c["replies"]}]
    first = True
    while True:
        if not first or a.once:
            mine = set()
            try:
                with open(own_batons_path(c), encoding="utf-8", errors="replace") as fh:
                    mine = set(lines_of(fh.read()))
            except OSError:
                pass
            allnew = [l for s in watched for l in new_lines(c, s, mine)]
            if allnew:
                allnew = [l for l in allnew if l.startswith("[URGENT]")] + [l for l in allnew if not l.startswith("[URGENT]")]
                f = os.path.join(state_dir(c), "inbox-new.txt")
                write_lines(f, allnew)
                say("TRINITY-NEW: %d line(s) saved to %s" % (len(allnew), f), *allnew)
                notice(c, "%d new line(s)" % len(allnew))
                return 0
            if a.once:
                say("TRINITY-NEW: 0 line(s)")
                return 0
        else:
            for s in watched:
                new_lines(c, s)              # remember where each file is now
        first = False
        while True:
            if over():
                say(T("watchEnd", a.max_minutes))
                return 3
            time.sleep(a.interval)
            if not update_remote(c):
                break

def cmd_hook(a):
    """Safe room-start wrapper. Never blocks (max --timeout s) and never just skips:
    ok -> latest place; offline / slow -> why + last confirmed result with its time + 3-minute background retry."""
    sd = HERE
    try:
        sd = state_dir(read_config(a.config))     # also sets the language
    except Exception:
        pass
    resume, good = os.path.join(sd, "resume.txt"), os.path.join(sd, "resume-lastgood.txt")

    def last_good(why):
        say(T("notNow", why))
        if os.path.isfile(good):
            say(T("lastGood", datetime.fromtimestamp(os.path.getmtime(good)).strftime("%m-%d %H:%M")))
            with open(good, encoding="utf-8-sig", errors="replace") as fh:
                say(*lines_of(fh.read()))
        start_retry(a.config)
        say(T("retrying"), "  -> " + os.path.join(sd, "retry-result.txt"))

    try:
        cmd = [sys.executable, os.path.abspath(__file__), "resume", "--lines", str(a.lines),
               "--timeout", str(max(3, a.timeout - 6))] + (["--config", a.config] if a.config else [])
        start = time.time()
        rc, out, _ = run(cmd, timeout=a.timeout, env=dict(os.environ, PYTHONIOENCODING="utf-8"), new_group=True)
        if rc == -9:
            last_good(T("tooSlow", a.timeout))
            return 0
        o = lines_of(out)
        fresh = os.path.isfile(resume) and os.path.getmtime(resume) >= start - 1
        if not fresh:
            why = next((l for l in o if "[Trinity]" in l), None) or (o[0] if o else T("unknown"))
            last_good(why)
            return 0
        with open(resume, encoding="utf-8") as fh:
            say(*lines_of(fh.read()))
        if any("[Trinity]" in l for l in o):     # shown from an older copy: keep trying
            start_retry(a.config)
            say(T("retrying"), "  -> " + os.path.join(sd, "retry-result.txt"))
        else:
            shutil.copyfile(resume, good)
    except Exception as e:
        last_good(str(e))
    live_watch_tip(a.config)
    return 0


def live_watch_tip(config):
    """The room-start output ends with the command that keeps this room linked live (watch).
    Without it a room only learns of other rooms when it next opens - the point of Trinity is that it keeps listening."""
    cmd = '"%s" "%s" watch' % (sys.executable, os.path.abspath(__file__))
    if config:
        cmd += ' --config "%s"' % os.path.abspath(config)
    say("", T("liveWatch", cmd))


def cmd_retry(a):
    """Background retry after a failed / slow check: every --every s, up to --tries times."""
    try:
        c = read_config(a.config)
    except Exception:
        return 2
    sd = state_dir(c)
    lock, result = os.path.join(sd, ".retry.lock"), os.path.join(sd, "retry-result.txt")
    if os.path.isfile(lock) and time.time() - os.path.getmtime(lock) < 400:   # a full retry takes about 4.5 min
        return 0
    write_text(lock, datetime.now().isoformat())
    why = ""
    try:
        write_text(result, "RUNNING %s\n" % datetime.now().strftime("%m-%d %H:%M"))
        for _ in range(a.tries):
            time.sleep(a.every)
            why = update_remote(c, 15)
            if why:
                continue
            resume_report(c, 15)
            shutil.copyfile(os.path.join(sd, "resume.txt"), os.path.join(sd, "resume-lastgood.txt"))
            write_text(result, T("retryOk", datetime.now().strftime("%m-%d %H:%M")) + "\n")
            notice(c, T("noticeOk", datetime.now().strftime("%H:%M")))
            return 0
        write_text(result, T("retryFail", datetime.now().strftime("%m-%d %H:%M"), why) + "\n")
        notice(c, T("noticeFail", why))
        return 1
    finally:
        try:
            os.remove(lock)
        except OSError:
            pass


def _ok(good, msg):
    say(("  [OK] " if good else "  [!!] ") + msg)
    return good


def _install_tools():
    """1. Python and git are there; on Windows the .ps1 helpers carry the BOM Windows PowerShell 5.1 needs."""
    if sys.version_info < (3, 8):
        return _ok(False, "Python 3.8 or newer needed (https://www.python.org/downloads/)")
    if not shutil.which("git"):
        hint = "https://git-scm.com/download/win" if IS_WIN else (
            "on a Mac run: xcode-select --install" if sys.platform == "darwin" else "install git with your package manager")
        return _ok(False, "git is not installed (%s)" % hint)
    _ok(True, "Python %d.%d / %s" % (sys.version_info[0], sys.version_info[1], run(["git", "--version"])[1].strip()))
    if IS_WIN:
        fixed = []
        for n in sorted(os.listdir(HERE)):
            p = os.path.join(HERE, n)
            if n.endswith(".ps1"):
                with open(p, "rb") as fh:
                    raw = fh.read()
                if not raw.startswith(b"\xef\xbb\xbf"):        # only files that lack it are rewritten
                    with open(p, "wb") as fh:
                        fh.write(b"\xef\xbb\xbf" + raw)
                    fixed.append(n)
        _ok(True, "Windows .ps1 helpers have the UTF-8 BOM" + (" (added to %s)" % ", ".join(fixed) if fixed else ""))
    return True


def _install_branch(a, repo):
    """2. The repo folder, and its branch as the SERVER names it (the local one may differ)."""
    if not os.path.isdir(repo) or not os.path.exists(os.path.join(repo, ".git")):
        _ok(False, "not a git repo folder: %s" % repo)
        return None
    if not git(repo, "remote", "get-url", "origin")[1].strip():
        _ok(False, "the repo has no 'origin' remote (it must be on GitHub or another git server)")
        return None
    branch = a.branch
    if not branch:
        out = git(repo, "ls-remote", "--heads", "origin", timeout=30)[1]
        remote = [l.split()[1].replace("refs/heads/", "", 1) for l in lines_of(out) if len(l.split()) > 1]
        if not remote:
            _ok(False, "could not read branches from the server (network / permission, or the repo is empty - push one commit first)")
            return None
        out = git(repo, "ls-remote", "--symref", "origin", "HEAD", timeout=30)[1]
        m = re.search(r"^ref:\s+refs/heads/(\S+)\s+HEAD", out, re.M)
        up = git(repo, "rev-parse", "--abbrev-ref", "@{upstream}")[1].strip().replace("origin/", "", 1)
        branch = next((x for x in (m.group(1) if m else "", up, "main", "master") if x and x in remote), remote[0])
    _ok(True, "repo %s (branch %s)" % (repo, branch))
    return branch


def _find_sources(a, repo):
    """The notes files: --sources, else the shared config, else guessed by name. Returns (list, guessed)."""
    lst = []
    for s in re.split(r"[,;]", a.sources or ""):
        if "=" in s:
            n, f = s.split("=", 1)
            lst.append({"name": n.strip(), "file": f.strip().replace("\\", "/")})
    shared = repo_path(repo, SHARED_CONFIG)
    if not lst and os.path.isfile(shared):
        try:
            lst = load_json(shared).get("sources") or []
        except ValueError:
            pass
    if lst:
        return lst, False
    # any room's notes file: by file name (voice, chat, duet, cloud, memo, log ...) or by folder (notes/, memo/ ...)
    word = r"(?i)(inbox|voice|duet|chat|cloud|call|room|memo|notes?|log|journal|통화|메모|듀엣|채팅|클라우드|작업)"
    skip = r"(?i)(^|/)(readme|license|changelog|claude)\.md$"
    used = set()
    for g in lines_of(git(repo, "ls-files")[1]):
        if len(lst) >= 6:
            break
        stem = os.path.splitext(g.split("/")[-1])[0]
        if (not g.endswith(".md") or g in (a.handoff, a.replies) or re.search(skip, g)
                or not (re.search(word, stem) or re.search(word + r"[^/]*/", g))):
            continue
        n = re.sub(r"[^\w가-힣]+", "-", stem).strip("-").lower() or "notes"
        k, i = n, 2
        while k in used:
            k, i = "%s%d" % (n, i), i + 1
        used.add(k)
        lst.append({"name": k, "file": g})
    return lst, True


def _install_config(a, repo, branch, cfg_path):
    """3. trinity.json (kept when it exists, unless --force)."""
    if os.path.isfile(cfg_path) and not a.force:
        return _ok(True, "trinity.json already exists - kept (use --force to rewrite)")
    lst, guessed = _find_sources(a, repo)
    if not lst:
        return _ok(False, 'no source files given or found. Re-run with --sources "voice=path/a.md,cloud=path/b.md"')
    lang = a.lang or lang_of_computer()
    if lang not in TEXT:
        lang = "en"      # other languages: English messages, the AI translates for the user
    cfg = {"repo": repo, "branch": branch, "sources": lst, "handoff": a.handoff, "replies": a.replies,
           "doneMark": "(done)", "urgentPrefixes": ["!"], "ntfyTopic": "", "lang": lang}
    write_text(cfg_path, json.dumps(cfg, ensure_ascii=False, indent=2) + "\n")
    _ok(True, "trinity.json written with %d source(s): %s" % (len(lst), ", ".join("%s=%s" % (s["name"], s["file"]) for s in lst)))
    if guessed:
        say("  [??] CHECK: these files were picked by their names. The AI should show them to the user and ask if they are",
            "       the right notes files. To change: install --force --sources \"name=path/file.md,name2=path/other.md\"")
    return True


def _install_server_files(a, c):
    """4. handoff / replies (and with --share: config + this program) must exist ON THE SERVER."""
    git(c["repo"], "fetch", "-q", "origin", c["branch"], timeout=60)
    new = []
    for f in (c["handoff"], c["replies"]):
        full = repo_path(c["repo"], f)
        if not os.path.isfile(full):
            os.makedirs(os.path.dirname(full), exist_ok=True)
            write_text(full, "# Trinity VCD %s (newest at bottom)\n\n" % f.split("/")[-1])
        if git(c["repo"], "cat-file", "-e", "origin/%s:%s" % (c["branch"], f))[0] != 0:
            new.append(f)
    if a.share:
        shared = {k: v for k, v in c.items() if k not in ("repo", "ntfyTopic", "ntfyServer", "stateDir")}
        sp = repo_path(c["repo"], SHARED_CONFIG)
        os.makedirs(os.path.dirname(sp), exist_ok=True)
        write_text(sp, json.dumps(shared, ensure_ascii=False, indent=2) + "\n")
        if os.path.realpath(os.path.dirname(sp)) != os.path.realpath(HERE):
            shutil.copyfile(os.path.abspath(__file__), repo_path(c["repo"], "trinity/trinity.py"))
        new += [f for f in (SHARED_CONFIG, "trinity/trinity.py")
                if git(c["repo"], "status", "--porcelain", "--", f)[1].strip()]
    if not new:
        return _ok(True, "handoff / replies files already there")
    if not on_branch(c):
        return _ok(False, T("wrongBranch", current_branch(c), c["branch"]))
    pushed, why = publish(c, new, "trinity: add " + ", ".join(new))
    if pushed:
        return _ok(True, "pushed: " + ", ".join(new))
    _ok(False, "created %s but could not push (%s). It goes up with the first handoff." % (", ".join(new), why or "network / permission"))
    return True


def _install_test_run(cfg_path):
    """5. A real run through the same wrapper a room-start hook uses, then the hook line to add."""
    rc, out, _ = run([sys.executable, os.path.abspath(__file__), "hook", "--config", cfg_path], timeout=40,
                     env=dict(os.environ, PYTHONIOENCODING="utf-8"))
    o = lines_of(out)
    good = _ok(any(l.startswith("TRINITY-RESUME") for l in o), "test run of trinity-resume")
    for l in o[:8]:
        say("      " + l)
    if not good:
        return False
    py = "python" if IS_WIN else "python3"
    say("", "Done. To show the latest place every time a room opens, add this line at the END of your room-start hook",
        "(it never blocks the hook: on error or after 12 s it shows why and stops):",
        '  %s "%s" hook' % (py, os.path.abspath(__file__)))
    if IS_WIN and os.path.isfile(os.path.join(HERE, "trinity-hook.ps1")):
        say("  (same thing for Windows PowerShell hooks: powershell -NoProfile -File \"%s\")" % os.path.join(HERE, "trinity-hook.ps1"))
    return True


def cmd_install(a):
    say("Trinity VCD install (v%s)" % VERSION)
    repo = os.path.abspath(a.repo)
    cfg_path = a.config or os.path.join(HERE, "trinity.json")
    if not _install_tools():
        return 1
    branch = _install_branch(a, repo)
    if not branch or not _install_config(a, repo, branch, cfg_path):
        return 1
    if not _install_server_files(a, read_config(cfg_path)):
        return 1
    say("[i] Free for individuals and small companies. Larger companies: 5 months free, then a commercial license (COMMERCIAL.md).")
    ok = _install_test_run(cfg_path)
    say("", "[?] AI: ask the user \"Shall I also set up the rules for your voice / chat / Duet rooms?\" - if yes, run:",
        '    "%s" "%s" rules%s' % (sys.executable, os.path.abspath(__file__),
                                  ' --config "%s"' % os.path.abspath(cfg_path) if a.config else ""))
    return 0 if ok else 1

RULES = {
    "ko": ["내 기록은 GitHub {repo} 에 있어. 이 방의 내 파일: {file}",
           "- 내가 말을 걸면 먼저 {handoff} 와 다른 기록 파일({others})의 끝 10줄을 읽어. 코딩 방이 새로 남긴 '받음'·'답' 줄이 있으면 그것부터 말해 줘.",
           "- \"저장할까요?\" 묻지 마. 결정·숫자·할 일이 나오면 바로 {file} 에 짧은 줄로 더해. (메일 보내기·게시·결제처럼 밖으로 나가는 일만 먼저 물어봐)",
           "- 대화가 길어지거나 내가 다른 방으로 옮기기 전에 {handoff} 에 \"done: ... | next: ...\" 한 줄을 남겨."],
    "en": ["My notes live on GitHub in {repo}. This room's file: {file}",
           "- Whenever I talk to you, first read the last 10 lines of {handoff} and of the other notes files ({others}). If a coding room left new 'received' / 'answer' lines, tell me those first.",
           "- Do NOT ask \"shall I save it?\". Whenever a decision, number or to-do comes up, append it right away as short lines to {file}. (Ask first only for things that leave the notes: sending mail, posting, paying.)",
           "- When the conversation is getting long, or before I move to another room, add one line \"done: ... | next: ...\" to {handoff}."],
}
RULES_ALL = {
    "ko": ["내 기록은 GitHub {repo} 에 있어. 방별 내 파일: {mapping}. 어느 방인지 모르겠으면 {default} 에 적고, 줄 앞에 [방 이름]을 붙여.",
           "- 내가 말을 걸면 먼저 {handoff} 와 기록 파일({allfiles})의 끝 10줄을 읽어. 코딩 방이 새로 남긴 '받음'·'답' 줄이 있으면 그것부터 말해 줘.",
           "- \"저장할까요?\" 묻지 마. 결정·숫자·할 일이 나오면 바로 이 방의 파일에 짧은 줄로 더해. (메일 보내기·게시·결제처럼 밖으로 나가는 일만 먼저 물어봐)",
           "- 대화가 길어지거나 내가 다른 방으로 옮기기 전에 {handoff} 에 \"done: ... | next: ...\" 한 줄을 남겨."],
    "en": ["My notes live on GitHub in {repo}. My file per room: {mapping}. If you cannot tell which room this is, write to {default} and start each line with [room name].",
           "- Whenever I talk to you, first read the last 10 lines of {handoff} and of the notes files ({allfiles}). If a coding room left new 'received' / 'answer' lines, tell me those first.",
           "- Do NOT ask \"shall I save it?\". Whenever a decision, number or to-do comes up, append it right away as short lines to this room's file. (Ask first only for things that leave the notes: sending mail, posting, paying.)",
           "- When the conversation is getting long, or before I move to another room, add one line \"done: ... | next: ...\" to {handoff}."],
}
RULES_PAGE = "https://claude.ai/projects"


def rules_all_text(c, rooms=None):
    """One rule text for ALL voice / chat / Duet rooms: pasted once into a Claude project's instructions,
    it applies to every chat in that project, new ones too.
    rooms: the sources those rooms may WRITE to (default: all). Every other source is only READ -
    so a file the user keeps by hand (e.g. a work log) is never written by the app rooms."""
    every = [(s["name"], s["file"]) for s in c["sources"]]
    files = [(n, f) for n, f in every if not rooms or n in rooms]
    mapping = ", ".join("%s → %s" % (n, f) for n, f in files)
    allfiles = ", ".join([f for _, f in every] + [c["replies"]])
    lines = RULES_ALL.get(LANG, RULES_ALL["en"])
    return [l.format(repo=repo_slug(c), mapping=mapping, default=files[0][1], handoff=c["handoff"], allfiles=allfiles)
            for l in lines]


def repo_slug(c):
    """owner/name of the GitHub (or other) remote, for the room rules; the folder name if there is no remote."""
    url = git(c["repo"], "remote", "get-url", "origin")[1].strip()
    m = re.search(r"[:/]([^/:]+/[^/]+?)(?:\.git)?/?$", url) if url else None
    return m.group(1) if m else os.path.basename(os.path.abspath(c["repo"]))


def rules_text(c, room):
    files = {s["name"]: s["file"] for s in c["sources"]}
    mine = files[room]
    others = ", ".join([f for n, f in files.items() if n != room] + [c["replies"]])
    lines = RULES.get(LANG, RULES["en"])
    return [l.format(repo=repo_slug(c), file=mine, handoff=c["handoff"], others=others) for l in lines]


def to_clipboard(text):
    """Copy text to the clipboard with what the computer already has. True if it worked."""
    try:
        if IS_WIN:
            fd, tmp = tempfile.mkstemp(suffix=".txt")
            with os.fdopen(fd, "w", encoding="utf-8-sig") as fh:
                fh.write(text)
            try:
                r = subprocess.run(["powershell", "-NoProfile", "-Command",
                                    "Get-Content -Raw -Encoding UTF8 -LiteralPath '%s' | Set-Clipboard" % tmp],
                                   capture_output=True, timeout=20, **NOWIN)
            finally:
                os.remove(tmp)
            return r.returncode == 0
        for cmd in (["pbcopy"], ["wl-copy"], ["xclip", "-selection", "clipboard"], ["xsel", "--clipboard", "--input"]):
            if shutil.which(cmd[0]):
                return subprocess.run(cmd, input=text.encode("utf-8"), timeout=20).returncode == 0
    except Exception:
        pass
    return False


def cmd_rules(a):
    """Room rules for the voice / chat / Duet rooms (Claude app): filled in, copied, settings page opened.
    Default: ONE text for all those rooms - pasted once into a Claude project's instructions it links the chats in that
    project (new ones too) and leaves the user's other chats alone. --room NAME: that room's own text (for a project's instructions).
    The app's instructions can only be changed by the user, so the user pastes once (Ctrl+V / Cmd+V) and saves."""
    c = read_config(a.config)
    names = [s["name"] for s in c["sources"]]
    rooms = [r.strip() for r in a.rooms.split(",") if r.strip()]
    for r in ([a.room] if a.room else []) + rooms:
        if r not in names:
            say("[!!] no room '%s' - rooms: %s" % (r, ", ".join(names)))
            return 1
    if a.room:
        text = rules_text(c, a.room)
        say("", "----- %s -----" % a.room, *text)
        where = "that room's project instructions (Claude app: the project > instructions)"
    else:
        text = rules_all_text(c, rooms)
        say("", "----- all rooms (%s) -----" % ", ".join(rooms or names), *text)
        if rooms:
            say("[i] only READ by those rooms (never written): " + ", ".join(
                s["file"] for s in c["sources"] if s["name"] not in rooms))
        where = ("the instructions of ONE Claude project (e.g. a project named Trinity) - only chats in that project are linked, "
                 "new chats you start in it too, your other chats stay as they are (to link every chat instead: Settings > instructions for Claude)")
    copied = to_clipboard("\n".join(text))
    say("")
    if copied:
        say("[OK] copied - paste it (Ctrl+V / Cmd+V) into %s, and save." % where)
    else:
        say("[i] could not copy automatically - copy the block above into %s, and save." % where)
    if not a.no_open:
        try:
            import webbrowser
            webbrowser.open(RULES_PAGE)
            say("[OK] opened " + RULES_PAGE)
        except Exception:
            say("[i] open this page yourself: " + RULES_PAGE)
    return 0

def _ver(s):
    return tuple(int(x) for x in re.findall(r"\d+", s)[:3])


def cmd_changes(a):
    """What changed since --since (the version the user had), newest first, and the 'You do' lines -
    the AI reads this when updating, does the rest itself and tells the person only what is theirs."""
    path = os.path.join(HERE, "CHANGELOG.md")
    if not os.path.isfile(path):
        say("[!!] CHANGELOG.md not found next to " + os.path.basename(__file__))
        return 1
    with open(path, encoding="utf-8-sig") as fh:
        text = fh.read()
    since = _ver(a.since) if a.since else None
    out, todo, take = [], [], False
    for line in text.splitlines():
        m = re.match(r"^## (\d+\.\d+\.\d+)", line)
        if m:
            take = since is None or _ver(m.group(1)) > since
            if take:
                out += ["", line]
            continue
        if take and line.strip():
            out.append(line)
            if "**You do:**" in line:
                todo.append("%s: %s" % (out[[i for i, l in enumerate(out) if l.startswith("## ")][-1]][3:].split()[0],
                                        line.split("**You do:**", 1)[1].strip()))
    if not any(l.startswith("## ") for l in out):
        say("Trinity %s - nothing new since %s" % (VERSION, a.since))
        return 0
    say("Trinity %s - changes%s:" % (VERSION, " since " + a.since if a.since else ""), *out)
    say("", "== You do (tell the person only these; the AI does everything else) ==", *(todo or ["nothing"]))
    return 0


def cmd_uninstall(a):
    """Remove what Trinity left on THIS computer. Your notes (memo files, handoff / replies logs) are never touched.
    --shared also removes trinity/config.json and trinity/trinity.py from the repo (one 'remove' commit, recoverable from history)."""
    say("Trinity VCD uninstall")
    try:
        c = read_config(a.config)
    except Exception as e:
        say("  [!!] %s" % e)
        return 1
    sd = state_dir(c)
    # 1. small per-computer files
    n = 0
    for f in os.listdir(sd):
        if f.startswith((".seen_", ".state_", ".retry.lock")) or f in ("resume.txt", "resume-lastgood.txt", "retry-result.txt", "inbox-new.txt"):
            os.remove(os.path.join(sd, f))
            n += 1
    if os.path.basename(sd) == "trinity" and os.path.basename(os.path.dirname(sd)) == ".git" and not os.listdir(sd):
        os.rmdir(sd)
    say("  [OK] removed %d small state file(s)" % n)
    # 2. the union-merge lines in .git/info/attributes
    rc, out, _ = git(c["repo"], "rev-parse", "--git-path", "info/attributes")
    attr = out.strip()
    if rc == 0 and attr:
        attr = attr if os.path.isabs(attr) else os.path.join(c["repo"], attr)
        if os.path.isfile(attr):
            mine = {"%s merge=union" % f for f in (c["handoff"], c["replies"], SHARED_CONFIG, "trinity/trinity.py")}
            with open(attr, encoding="utf-8-sig", errors="replace") as fh:   # v1.0 wrote it with a BOM
                keep = [l.rstrip("\r\n").lstrip("﻿") for l in fh if l.strip().lstrip("﻿") not in mine]
            keep = [l for l in keep if l.strip()]
            if keep:
                write_lines(attr, keep)
            else:
                os.remove(attr)
    say("  [OK] removed the merge setting from .git/info/attributes")
    # 3. optional: the shared copy in the repo
    if a.shared:
        files = [f for f in (SHARED_CONFIG, "trinity/trinity.py") if os.path.isfile(repo_path(c["repo"], f))]
        if files and not on_branch(c):
            say("  [!!] " + T("wrongBranch", current_branch(c), c["branch"]))
        elif files:
            git(c["repo"], "rm", "-q", "--", *files)
            if publish(c, files, "trinity: remove shared copy")[0]:
                say("  [OK] removed from the repo: " + ", ".join(files))
            else:
                say("  [!!] removed %s here but could not push - it goes up with the next push" % ", ".join(files))
    # 4. what only the user / the AI can do
    py = "python" if IS_WIN else "python3"
    say("", "Left for you (the AI should ASK before each one):",
        "  - remove the Trinity line from the room-start hook (%s \"%s\" hook)" % (py, os.path.abspath(__file__)),
        "  - remove the '## Trinity VCD' part from CLAUDE.md and the room rules from other rooms' instructions",
        "  - move this folder to the trash: %s" % HERE,
        "Kept (your notes): %s" % ", ".join([s["file"] for s in c["sources"]] + [c["handoff"], c["replies"]]))
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(
        prog="trinity", description="Trinity VCD v%s - continue from wherever you worked last" % VERSION,
        epilog="exit codes: 0 ok (hook: always 0) / 1 not done, the reason is printed (e.g. baton not pushed, "
               "install step failed) / 2 cannot check at all (no git, no repo, no config) / 3 watch gave up after --max-minutes")
    p.add_argument("--version", action="version", version="Trinity VCD " + VERSION)
    sub = p.add_subparsers(dest="cmd")
    def add(name, help_):
        s = sub.add_parser(name, help=help_)
        s.add_argument("--config", default="")
        s.add_argument("--verbose", action="store_true", help="show every git call and its error (to find out why)")
        return s
    s = add("resume", "where work happened last, and its last lines")
    s.add_argument("--lines", type=int, default=15)
    s.add_argument("--no-fetch", action="store_true")
    s.add_argument("--timeout", type=int, default=8)
    s = add("handoff", "leave one 'done / next' line for the next room")
    s.add_argument("--room", required=True)
    s.add_argument("--done", required=True)
    s.add_argument("--next", default="")
    s = add("watch", "wait until another room adds lines, print them, exit")
    s.add_argument("--interval", type=int, default=120)
    s.add_argument("--once", action="store_true", help="look one time and stop")
    s.add_argument("--max-minutes", type=int, default=0, help="give up after this long (0 = never)")
    s = add("hook", "safe room-start version of resume (never blocks)")
    s.add_argument("--timeout", type=int, default=12)
    s.add_argument("--lines", type=int, default=8)
    s = add("retry", "background re-check (started by hook)")
    s.add_argument("--tries", type=int, default=6)
    s.add_argument("--every", type=int, default=30)
    s = add("install", "set up for a repo (safe to run again)")
    s.add_argument("--repo", required=True)
    s.add_argument("--sources", default="", help='"voice=notes/voice.md,cloud=notes/cloud.md"')
    s.add_argument("--branch", default="")
    s.add_argument("--handoff", default="trinity/handoff.md")
    s.add_argument("--replies", default="trinity/replies.md")
    s.add_argument("--lang", default="")
    s.add_argument("--force", action="store_true")
    s.add_argument("--share", action="store_true", help="also put the settings and this file in the repo (trinity/) for cloud rooms")
    s = add("rules", "room rules for voice / chat / Duet rooms: filled in, copied, settings page opened")
    s.add_argument("--room", default="", help="one room's own rules (for a project); default: one text for all rooms")
    s.add_argument("--rooms", default="", help='rooms that may write, e.g. "voice,duet" (others are only read); default: all')
    s.add_argument("--no-open", action="store_true", help="do not open the settings page")
    s = add("changes", "what changed since a version, and what the person has to do (for updating)")
    s.add_argument("--since", default="", help="the version you had, e.g. 1.1.1")
    s = add("uninstall", "remove what Trinity left on this computer (your notes are kept)")
    s.add_argument("--shared", action="store_true", help="also remove trinity/config.json and trinity/trinity.py from the repo")
    a = p.parse_args(argv)
    if getattr(a, "verbose", False):
        os.environ["TRINITY_DEBUG"] = "1"        # also for the programs Trinity starts itself
    if not a.cmd:
        p.print_help()
        return 0
    try:
        return {"resume": cmd_resume, "handoff": cmd_handoff, "watch": cmd_watch, "hook": cmd_hook,
                "retry": cmd_retry, "install": cmd_install, "rules": cmd_rules, "changes": cmd_changes, "uninstall": cmd_uninstall}[a.cmd](a) or 0
    except TrinityError as e:
        say("[Trinity] %s" % e)
        return 0 if a.cmd == "hook" else 2
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
