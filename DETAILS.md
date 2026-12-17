# Trinity VCD — 자세히 (Details)

## 어느 컴퓨터든 파일 하나 (v1.1)
- 프로그램은 **`trinity.py` 하나**입니다. 윈도우(32·64비트)·맥(인텔·M칩)·리눅스(Claude 클라우드 코드방 포함)에서 같은 파일이 돕니다. 판을 나누지 않으니 고칠 곳도 한 군데입니다.
- 필요한 것: **파이썬 3.8 이상 + git**(둘 다 무료). 따로 까는 부품(패키지)은 없습니다.
  - 윈도우: https://www.python.org/downloads/ · https://git-scm.com/download/win
  - 맥: 터미널에서 `xcode-select --install` (git·python3가 같이 깔림)
  - 리눅스·클라우드방: 보통 이미 있음
- 윈도우의 옛 이름(`trinity-hook.ps1` 등)도 그대로 됩니다. 속은 `trinity.py`를 부릅니다.
- **AI 없이 설치:** 윈도우 `setup-windows.cmd`, 맥 `setup-mac.command`를 더블클릭 → 파이썬·git이 없으면 공식 경로로 설치(동의 창은 직접 누름) → 기록 폴더를 창에 끌어다 놓고 Enter.
  맥이 더블클릭을 막으면 터미널에서 `bash setup-mac.command` 로 실행.

## 어떤 방이든 됩니다 (있는 방만)
| 방 | 하는 방법 |
|---|---|
| PC·맥 코드방 (Claude Code 등) | 프로그램이 돌아갑니다: 열릴 때 '마지막 곳' 자동 표시 · 말할 때마다(매 턴) 이 방이 못 본 다른 방 새 줄 표시 · 끝날 때 바통 · 쉬는 동안 감시 |
| 클라우드 코드방 (리눅스) | 저장소 안 `trinity/`에 설정·프로그램을 두면(`install --share`) 설치 없이 `python3 trinity/trinity.py resume` |
| 음성방 · 채팅방 · 듀엣 | 프로그램 없이 **규칙 한 단락**으로: 말을 걸 때마다 GitHub의 바통·기록을 **그 방이 마지막으로 쓴 줄 다음부터 끝까지 전부** 읽고(못 찾으면 끝 40줄, 40줄이 넘으면 40줄씩 끊어 읽고 요약 — 1.1.6, 그 전엔 '끝 10줄'이라 쌓인 보고를 놓칠 수 있었음) 코드방의 새 답부터 말하기('확인할까요?' 묻지 않고 기록 파일 전부 먼저 확인, 첫 답은 '저쪽 방에서 이렇게 해서 이런 얘기를 하셨네요'부터, 줄 시각은 올리기 직전 실제 시각·모르면 '(추정)', 잘못 알아들었으면 무엇을 어떻게 고칠지 먼저 — 1.1.6), 결정이 나올 때마다 바로 올리기. 설치 때 `trinity.py rules`가 **모든 방 공용 문구**를 채우고, 설치하는 AI가 브라우저 도구(Claude in Chrome)로 프로젝트 하나의 지시문에 직접 넣고 저장·확인(처음 '네' 한 번에 포함, 사람 붙여넣기 없음 — 1.1.6) (그 프로젝트 안 대화만 연결, 새 대화도 저절로, 다른 대화는 그대로) |

듀엣·클라우드방이 없어도 됩니다. 음성방 하나 + PC만, 또는 클라우드방 + PC만이어도 됩니다.
방이 꽉 차서 **새 방**을 열어도 같은 기록 파일을 쓰므로 따로 설정할 것이 없습니다.

## 무료 요금제로는 어디까지?
- Trinity 자체는 무료이고 Claude 없이도 돕니다(명령을 직접 치면 됨).
- Claude **무료판에는 PC 코드방(Claude Code)이 없습니다** → 무료판은 명령을 직접 치거나 다른 무료 AI 도구로 돌립니다.
- 음성방·커넥터는 무료판에도 있습니다(2026년 2월부터). 다만 기본 GitHub 연결은 **모든 요금제에서 읽기만** 됩니다.
- 요금제 내용은 바뀔 수 있으니 https://claude.com/pricing 에서 확인하세요.

## 음성·채팅방이 '올리기'까지 하려면
- Claude 앱의 **기본 GitHub 연결은 읽기 전용**입니다(무료 포함 모든 요금제, 공식 문서 https://claude.com/docs/connectors/github ).
- 그 방이 기록을 **올리려면** 쓰기 권한이 있는 GitHub 연결(MCP 등)이 필요합니다. 요금제에 따라 안 될 수 있습니다.
- 쓰기가 안 되는 방도 **이어받기(읽기)는 됩니다.** 그 방에서 정한 것은 PC 방에 말해 주세요.

## 실시간으로 이어지는 방법 (세 방 연결)
- **코드방(PC):** 방이 열리면 맨 끝에 "[실시간 연결] 이 명령을 뒤에서 켜 두세요"가 나오고 AI가 감시(`watch`)를 켭니다. 감시는 **AI 없이 도는 작은 프로그램**이라 사용량(비용)이 들지 않습니다. 새 줄이 올라왔을 때만 AI가 깨어나 **"받음" 한 줄을 먼저** 남기고 일한 뒤 답을 올립니다.
- **매 턴 확인(1.1.4):** 감시는 그것을 켠 방만 깨웁니다. 그래서 사용자가 말할 때마다 inbox가 그 방이 아직 못 본 줄을 보여 줍니다(방마다 따로 셈). 감시를 다른 방이 켰거나 깜빡 안 켰어도 놓치지 않습니다. 감시는 컴퓨터에 하나만 돕니다 — 새로 켠 방이 넘겨받고, 옛 감시는 스스로 멈춥니다. 두 훅(방 시작·매 턴)은 설치할 때 자동으로 등록됩니다.
- **확인 단계 3개(1.1.5, 늘 켜 둠):** ① 다른 방 줄을 이어받으면 일하기 전에 '제가 이해한 할 일' 세 줄(짐작은 '추정') ② 코드를 GitHub에 올리기 전에 Claude Code가 사람에게 '이게 무엇을 바꾸는지'(저장소·커밋·파일) 한 문제를 묻고, 답한 뒤에 올림(기록 저장소는 묻지 않음) ③ 파일을 고치거나 명령을 돌린 턴이 끝나기 전, AI가 한 번 더 '부탁한 것 vs 한 것'을 점검하고 고친 것은 실제로 돌린 결과를 보여 줌. 끄는 기능은 없고, 훅 4개(방 시작·매 턴·올리기 전·끝내기 전)는 설치 때 자동 등록.
- **1.1.6에서 바뀐 것:** ① 대신 **원문 줄마다 번호(#3fa9c1)**, AI는 줄마다 답 한 줄('#번호 이해: … / 했음' 또는 '… / 못 함: 이유'). 목록은 프로그램이 들고 있어서, 번호 달린 답이 없는 줄은 다음 턴(같은 컴퓨터의 새 방 포함)에 '⚠ #번호 줄 대답 없음'으로 다시 뜸. ③도 이 목록 기준(그 줄을 본 방만 한 번 돌려보냄, 점검할 줄이 없으면 뜨지 않음). 훅은 셸 없이(command = 파이썬, args = ["-c", 작은 시작 코드, trinity.py, 명령] — trinity.py가 지워져도 종료 코드 0 + ⚠ 알림, 그냥 파이썬이면 2 = 막힘) 등록돼 윈도우(Git Bash 없어도)·맥·리눅스 같은 형식, 훅이 아예 못 돌아도 일은 계속(onFailure continue), 훅 명령은 어떤 오류에도 막기(종료 코드 2)를 내지 않음. 대신 훅이 고장 나면(옛 한 줄 형식·옮겨진 파일·돌다 난 오류) 다음 턴(방 시작 포함) 첫 줄에 '⚠ Trinity 훅 고장 N건'과 무엇이 문제인지가 뜸.
- **음성방·채팅방·듀엣:** 밖에서 깨울 수 없습니다(앱 대화는 사람이 말을 걸어야 움직임). 대신 규칙대로 **말을 걸 때마다 자기가 마지막으로 쓴 줄 다음부터 끝까지 빠짐없이 읽어서**(40줄이 넘으면 나눠 다 읽은 뒤 한 번에 요약) 다른 방에서 있었던 일과 코드방의 받음·답을 먼저 알려 줍니다.
- 그래서 사람은 아무 방에나 말하면 되고, 따로 "확인해 줘"라고 시킬 필요가 없습니다.

## 바통을 안 남기면?
- 그래도 끊기지 않습니다. 새 방은 각 기록 파일이 마지막으로 바뀐 시각과 끝줄로 '마지막 곳'을 압니다.
- 다만 **마지막으로 올린 뒤의 이야기는 빠집니다.** 그래서 지침은 "올릴까요?"라고 묻지 않고 **결정·숫자·할 일이 나올 때마다 바로 올리게** 합니다.

## 인터넷이 안 되거나 느릴 때
- 방 열림을 막지 않습니다(최대 12초).
- 건너뛰지 않고 **이유**(인터넷 끊김 / GitHub 느림 / 권한 / 폴더 없음)와 **마지막으로 확인된 결과를 시각과 함께** 보여 줍니다. 짐작하지 않습니다.
- 뒤에서 30초마다 최대 3분 다시 확인합니다. AI 사용량·요금 0.
- 바통을 못 올리면 "못 올림 - PC에만 저장됨"이라고 **이유와 함께** 알리고 다음에 같이 올라갑니다. 두 방이 동시에 올려도 두 줄 다 남습니다.
- '마지막 곳'은 GitHub에 **올라간 순서**로 정합니다. 어느 컴퓨터 시계가 틀려 있어도 순서가 꼬이지 않고, 시계가 다르면 그렇다고 알려 줍니다.

## 알려진 한계 (솔직히)
- 파이썬 3.8 이상과 git이 있어야 합니다(설치 때 AI가 깔아 줌). 설치가 막힌 회사 PC에서는 못 씁니다.
- '마지막 곳'은 **올라간 기록**으로만 압니다. 방에서 말만 하고 안 올린 것은 모릅니다.
- 음성·채팅방은 Claude 기본 GitHub 연결이 읽기 전용이라, 쓰기 연결이 없으면 이어받기만 됩니다.
- 이 폴더에 **커밋 안 한 수정**이 있고 GitHub보다 뒤처져 있으면 바통은 PC에만 남습니다(이유·파일 이름을 알려 줌). 수정을 커밋하거나 되돌리면 다음에 같이 올라갑니다.
- 바통을 올릴 때, 같은 가지에 아직 안 올린 다른 커밋이 있으면 그것도 같이 올라갑니다(git이 원래 그렇게 동작).
- 감시(watch)는 코드방이 열릴 때 AI가 켭니다. 컴퓨터를 켤 때 저절로 켜지지는 않습니다.
- 음성·채팅·듀엣 방은 혼자 깨어나 먼저 알려 주지 못합니다(말을 걸면 그때 최신부터 읽음). 앱 지시문은 프로그램 혼자 못 바꿔서, 설치하는 AI가 브라우저 도구로 넣습니다(claude.ai 로그인과 Claude Code 허용 창 '허용'은 사람 — 설치 시작 때 한 번에 안내).
- 설치 화면 안내는 영어입니다(방 열림·바통 안내는 5개 언어). AI가 설치하면 AI가 번역해 줍니다.
- 안내 문구는 5개 언어(한·영·일·중·스페인)이고 그 밖은 영어로 나옵니다(AI가 번역).
- 저장소 하나·가지 하나만 봅니다. 방 열림 자동 표시는 시작 훅이 있는 도구(Claude Code 등)에서만 됩니다.
- 맥 더블클릭 설치 파일은 실제 맥에서 눌러 보지 못했습니다(프로그램 본체는 GitHub의 맥 컴퓨터에서 전체 시험).

## 설정
- `trinity.json`(이 컴퓨터, 프로그램 옆) 이 **우선**, 없으면 저장소 안 `trinity/config.json`(모든 방 공용).
- 공용 설정에는 이 컴퓨터 경로·알림 주소를 넣지 않습니다.

## 안전·정보 유출
- **밖으로 나가는 것은 git이 사용자 본인 저장소와 주고받는 것뿐**입니다. 사용 기록을 보내는 기능은 없습니다.
- 휴대폰 알림(ntfy)은 **기본으로 꺼져 있고** `ntfyTopic`을 넣을 때만 작동합니다. ⚠ 주제 이름을 아는 사람은 **누구나 알림을 읽을 수 있습니다** → 20자 이상 무작위로(짧으면 프로그램이 경고).
- GitHub는 `git fetch` + `git show`로만 읽습니다. 작업 폴더를 당기거나(pull) 되돌리지(reset) 않습니다.
- 기존 기록은 읽기만 합니다. Trinity가 커밋하는 것은 바통·답장 파일(그리고 `--share` 때 설정·프로그램)뿐입니다.
- 비밀번호·토큰·키를 묻거나 저장하지 않습니다.

## 직접 쓸 때 (윈도우는 `python`, 맥·리눅스는 `python3`)
```
python3 trinity.py install --repo ~/my-repo --sources "voice=notes/voice.md,cloud=notes/cloud.md" [--share]
python3 trinity.py resume
python3 trinity.py handoff --room code --done "한 일" --next "다음 할 일"
python3 trinity.py watch [--once] [--max-minutes 60]
python3 trinity.py inbox                      # 매 턴(훅): 이 방이 못 본 다른 방 줄
python3 trinity.py rules [--rooms voice,duet] [--room voice] [--no-open]   # 앱 방 공용 규칙: 채우기·복사·프로젝트 화면 열기
# --rooms: 앱 방이 "쓰는" 파일만 고름. 나머지(예: 손으로 관리하는 작업 기록)는 읽기만 하고 절대 쓰지 않음
```
문제가 생기면 아무 명령 뒤에 `--verbose` → git이 무엇을 했고 왜 안 됐는지 보입니다. 끝 번호: 0 됨 / 1 못 함(이유 표시) / 2 확인 자체가 안 됨 / 3 감시 시간 끝.
방 열림 자동 실행: 기존 시작 훅 **맨 끝에** `python3 <폴더>/trinity.py hook` (윈도우 옛 방식: `powershell -NoProfile -File <폴더>\trinity-hook.ps1`)

## 지우기
AI에게 **"Trinity 지워"** → `trinity.py uninstall`(이 컴퓨터 흔적 지움) → 훅 줄·CLAUDE.md 부분은 물어보고 지움 → 폴더는 휴지통으로.
AI가 훅(특히 '올리기 전 질문' guard) 빼기를 거절하면 사람이 직접: `uninstall-windows.cmd` / `uninstall-mac.command` 더블클릭 → Y, 또는 `<파이썬 전체 경로> trinity.py uninstall --hooks`. 저장소 `.claude/settings.json`에서 trinity.py를 부르는 줄만 빼고 다른 훅·설정은 그대로, 지우기 전 파일은 `settings.json.trinity-uninstall-bak`. 윈도우에서 사람이 쓸 파이썬이 없으면(앱 안 파이썬만 있는 경우) `.cmd`가 윈도우 PowerShell로 훅만 뺍니다(`trinity-unhook.ps1`).
안내에 나오는 명령은 `python`이 아니라 **파이썬 전체 경로**입니다. 그 파이썬이 앱(예: Claude 데스크톱 앱) 전용 저장소에 깔려 있으면 사람 터미널에선 안 보일 수 있다고 `[i]` 줄로 알려 줍니다.
기록(메모·바통)은 지우지 않습니다. 저장소에 올린 `trinity/` 사본은 물어보고 `--shared`로 지웁니다(기록에 남아 되살릴 수 있음).

## 파일
`trinity.py` 전부(설치·지우기·마지막 곳·바통·감시·방 열림·재확인·방 규칙·안내 문구) · `trinity-*.ps1` 윈도우 옛 이름용 얇은 포장 ·
`setup-windows.cmd` / `setup-mac.command` 더블클릭 설치 · `uninstall-windows.cmd` / `uninstall-mac.command` 더블클릭 지우기(훅까지, `trinity-unhook.ps1` = 파이썬 없을 때) ·
`test/test_quick.py` 빠른 시험(몇 초) · `test/test_trinity.py` 전체 시험(임시 저장소에서 전부 돌림, 실제 저장소는 안 건드림, 약 7분) · `CHANGELOG.md` 판 기록

---

## English (short)
- **One file, any computer:** `trinity.py` runs on Windows (32/64-bit), Mac (Intel/Apple silicon) and Linux (cloud coding rooms). Needs Python 3.8+ and git only; no packages.
- **Any rooms, only the ones you have:** coding rooms run the program; voice / chat / Duet rooms follow a short rule (`trinity.py rules` fills in ONE text for all those rooms, copies it and opens the Claude projects page - paste it once into one project's instructions; only chats in that project are linked, new ones too; `--rooms voice,duet` = files the app rooms may write, the rest is read only). Whenever you talk to such a room it reads the latest lines first and tells you a coding room's new answers first; the coding room's `watch` (no AI, no usage) wakes the AI only when new lines arrive. Cloud rooms read `trinity/config.json` in the repo (`install --share`), no install needed.
- **Free plan:** Trinity is free and works without Claude (run the commands yourself). Claude's Free plan has no Claude Code; the built-in GitHub connector is read-only on every plan.
- **Offline / slow:** never blocks (12 s), says why, shows the last confirmed result with its time, retries 3 min, no AI usage.
- **Privacy:** the only traffic is git with your own repo; the optional phone notice (ntfy) is off by default. Never asks for secrets.
- **LATEST** follows the upload order on the server, not the computers' clocks.
- **Known limits:** needs Python 3.8+ and git; only knows what was pushed; voice/chat rooms without a write connector can only read; a baton stays local (with the reason) when the folder has uncommitted changes AND is behind the server; `watch` is started by the AI when a coding room opens (not at computer start); voice / chat rooms cannot be woken from outside (they read the latest when you talk to them); the app's instructions need one paste by you; 5 message languages, others get English; one repo and one branch; the Mac double-click setup was not run on a real Mac (the program itself is tested on macOS in CI).
- **Feedback:** bugs, annoyances, wishes — open an Issue.
