# Trinity VCD — Voice to Code and Duet

![Trinity VCD 설명](assets/demo-ko.gif)

**AI 방(대화)이 여러 개여도, 마지막으로 일한 방부터 이어받게 방끼리 연결합니다.**

> **설치하는 AI가 묻는 것을 다 이해하고 답해야 정상 작동합니다.** 설치는 처음 한 번 할 일을 다 알려 주고 '네' 한 번이면 끝까지 갑니다.
> 이 '할 일 한 화면 + 네 한 번'은 **설치하는 AI가 묻는 것**입니다. 설치 프로그램(`trinity.py install`·setup 파일) 자체는 묻지 않고 바로 설치합니다 — 사람이 명령을 직접 치면 그 질문은 안 뜹니다.

1. **필요:** GitHub 계정(없는 분만 가입) · **PC 또는 맥**(파이썬 3.8 이상·git, 둘 다 무료) · 음성·채팅방이 기록을 **올리려면** 쓰기 되는 GitHub 연결(Claude 기본 연결은 읽기만 됨 → 그 방은 이어받기만)
2. **설치:** AI에게 이 폴더를 주고 **"설치해"** — 나머지는 AI가 알아서 합니다(파이썬·git 없으면 깔기, 코드방 자동 시작·매 턴 새 줄 확인·올리기 전 질문·끝내기 전 점검 훅 등록, 실시간 감시 켜기) · AI 없이: `setup-windows.cmd` / `setup-mac.command` 더블클릭 → 기록 폴더 끌어다 놓기
3. **음성·채팅·듀엣 방:** 설치하는 AI가 브라우저 도구(Claude in Chrome)로 **Claude 프로젝트 하나(예: Trinity)의 지시문에 방 규칙을 직접 넣고 저장·확인**합니다(처음 '네'에 들어 있음, 붙여넣기 없음). 미리 준비: claude.ai 로그인, Claude in Chrome 연결, Claude Code 허용 창이 뜨면 '허용'.
    그 프로젝트 안의 대화만 연결되고(새로 만드는 대화도 저절로), 다른 대화는 그대로입니다. 그 방들은 말을 걸 때마다 **자기가 마지막으로 쓴 줄 다음부터 끝까지 전부** 읽습니다(40줄이 넘으면 끊어 읽고 요약 — 쌓인 보고를 놓치지 않게). '확인할까요?' 묻지 않고 먼저 확인해 **다른 방에서 있었던 일부터** 말해 주고, 줄 시각은 실제 시각으로 적습니다
4. **끝.** 어느 방에 말을 걸어도 마지막으로 일한 곳부터 이어받고, 코드방은 다른 방의 새 줄을 10초~2분 안에 받아 답합니다. 새 판이 나오면 AI에게 **"Trinity 업데이트해"** → AI가 알아서 바꾸고 사람이 할 일만 알려 줌([CHANGELOG.md](CHANGELOG.md) 판마다 '사람이 할 일' 한 줄). 지우려면 AI에게 **"지워"**(기록은 남김). AI가 훅(특히 '올리기 전 질문', AI 자신의 안전장치) 빼기를 거절하면 **사람이 직접**: `uninstall-windows.cmd` / `uninstall-mac.command` 더블클릭 → Y(훅까지 지움, 다른 설정은 그대로, 지우기 전 파일은 `settings.json.trinity-uninstall-bak`로 남김) · 명령으로는 `<파이썬 전체 경로> trinity.py uninstall --hooks`

더 알고 싶으면 → [DETAILS.md](DETAILS.md) · **개인·작은 회사 무료, 큰 회사는 5개월 무료 체험 뒤 구매**([COMMERCIAL.md](COMMERCIAL.md)) · 버그·불편한 점·원하는 기능은 무엇이든 **Issues**에 남겨 주세요(고쳐서 다시 배포합니다)

---

![Trinity VCD demo](assets/demo-en.gif)

**Connects your AI rooms (voice, chat, cloud, PC coding agent) so a new room continues from wherever you worked last.**

> **Trinity works properly only if every question the installing AI asks is understood and answered.** The install tells you everything once at the start; one "yes" takes it to the end.
> That start screen and "yes" come from **the installing AI**. The installer itself (`trinity.py install`, the setup files) asks nothing and installs right away - if you type the command yourself, there is no such question.

1. **Needs:** a GitHub account (sign up only if you have none) · **a PC or a Mac** (Python 3.8+ and git, both free) · for voice/chat rooms to **save** notes, a GitHub connection that can write (Claude's built-in GitHub connection is read-only, so those rooms can only read)
2. **Install:** give this folder to your AI agent and say **"install this"** — the AI does the rest (Python / git if missing, auto-start, every-turn, before-push question and end-of-turn self-check hooks in the coding room, live watch) · without an AI: double-click `setup-windows.cmd` / `setup-mac.command` and drag your notes folder in
3. **Voice / chat / Duet rooms:** with its browser tool (Claude in Chrome) the installing AI **puts the room rules into ONE Claude project's instructions (e.g. "Trinity") itself, saves and checks them** (part of the one start "yes" - no pasting). Have ready: signed in to claude.ai, Claude in Chrome connected, click "Allow" when Claude Code shows a permission window.
   Only chats in that project are linked (new ones too); your other chats stay as they are. Each time you talk to them, those rooms read **everything after the last line they wrote** (over 40 lines: read in parts and summarized - so no report piled up in between is missed). They check without asking "shall I check?", **tell you first what happened in the other rooms**, and stamp lines with the real time
4. **Done.** Whichever room you talk to continues from the latest place, and the coding room picks up new lines from the other rooms within seconds to minutes. New version: tell your AI **"update Trinity"** - it updates and tells you only what is yours to do (each version in [CHANGELOG.md](CHANGELOG.md) ends with a 'You do' line). To remove it, tell your AI **"uninstall this"** (your notes stay). If the AI refuses to take out the hooks (above all the "before a push" question - its own safety check), **do it yourself**: double-click `uninstall-windows.cmd` / `uninstall-mac.command` and type Y (hooks included; every other setting stays; the file before is kept as `settings.json.trinity-uninstall-bak`) · as a command: `<full path of Python> trinity.py uninstall --hooks`

More → [DETAILS.md](DETAILS.md) · **Free for individuals and small companies; larger companies: 5 months free, then buy** ([COMMERCIAL.md](COMMERCIAL.md)) · Bugs, annoyances, wishes: anything goes in **Issues** (we fix and re-release) · Other languages: ask your AI to explain this page.
