# Trinity VCD — Voice to Code and Duet

![Trinity VCD 설명](assets/demo-ko.gif)

**AI 방(대화)이 여러 개여도, 마지막으로 일한 방부터 이어받게 방끼리 연결합니다.**

1. **필요:** GitHub 계정(없는 분만 가입) · **PC 또는 맥**(파이썬 3.8 이상·git, 둘 다 무료) · 음성·채팅방이 기록을 **올리려면** 쓰기 되는 GitHub 연결(Claude 기본 연결은 읽기만 됨 → 그 방은 이어받기만)
2. **설치:** AI에게 이 폴더를 주고 **"설치해"** — 나머지는 AI가 알아서 합니다(파이썬·git 없으면 깔기, 코드방 자동 시작, 실시간 감시 켜기) · AI 없이: `setup-windows.cmd` / `setup-mac.command` 더블클릭 → 기록 폴더 끌어다 놓기
3. **음성·채팅·듀엣 방:** 설치 끝에 AI가 **"이 방들 규칙도 설정할까요?"** 묻습니다 → "응" → 모든 방 공용 문구가 채워져 **복사되고 Claude 프로젝트 화면이 열립니다** → 프로젝트 하나(예: Trinity)의 지시문 칸에 **붙여넣기·저장** 한 번이면 끝. 그 프로젝트 안의 대화만 연결되고(새로 만드는 대화도 저절로), 다른 대화는 그대로입니다
4. **끝.** 어느 방에 말을 걸어도 마지막으로 일한 곳부터 이어받고, 코드방은 다른 방의 새 줄을 10초~2분 안에 받아 답합니다. 새 판이 나오면 AI에게 **"Trinity 업데이트해"** → AI가 알아서 바꾸고 사람이 할 일만 알려 줌([CHANGELOG.md](CHANGELOG.md) 판마다 '사람이 할 일' 한 줄). 지우려면 AI에게 **"지워"**(기록은 남김)

더 알고 싶으면 → [DETAILS.md](DETAILS.md) · **개인·작은 회사 무료, 큰 회사는 5개월 무료 체험 뒤 구매**([COMMERCIAL.md](COMMERCIAL.md)) · 버그·불편한 점·원하는 기능은 무엇이든 **Issues**에 남겨 주세요(고쳐서 다시 배포합니다)

---

![Trinity VCD demo](assets/demo-en.gif)

**Connects your AI rooms (voice, chat, cloud, PC coding agent) so a new room continues from wherever you worked last.**

1. **Needs:** a GitHub account (sign up only if you have none) · **a PC or a Mac** (Python 3.8+ and git, both free) · for voice/chat rooms to **save** notes, a GitHub connection that can write (Claude's built-in GitHub connection is read-only, so those rooms can only read)
2. **Install:** give this folder to your AI agent and say **"install this"** — the AI does the rest (Python / git if missing, auto-start in the coding room, live watch) · without an AI: double-click `setup-windows.cmd` / `setup-mac.command` and drag your notes folder in
3. **Voice / chat / Duet rooms:** at the end the AI asks **"Set up the rules for those rooms too?"** → yes → one text for all those rooms is filled in, **copied, and the Claude projects page opens** → **paste and save** it once in ONE project's instructions (e.g. "Trinity"). Only chats in that project are linked (new ones too); your other chats stay as they are
4. **Done.** Whichever room you talk to continues from the latest place, and the coding room picks up new lines from the other rooms within seconds to minutes. New version: tell your AI **"update Trinity"** - it updates and tells you only what is yours to do (each version in [CHANGELOG.md](CHANGELOG.md) ends with a 'You do' line). To remove it, tell your AI **"uninstall this"** (your notes stay).

More → [DETAILS.md](DETAILS.md) · **Free for individuals and small companies; larger companies: 5 months free, then buy** ([COMMERCIAL.md](COMMERCIAL.md)) · Bugs, annoyances, wishes: anything goes in **Issues** (we fix and re-release) · Other languages: ask your AI to explain this page.
