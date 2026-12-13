# Trinity VCD — Voice to Code and Duet

![Trinity VCD 설명](assets/demo-ko.gif)

**AI 방(대화)이 여러 개여도, 마지막으로 일한 방부터 이어받게 방끼리 연결합니다.**

1. **필요:** GitHub 계정(없는 분만 가입) · **PC 또는 맥**(파이썬 3.8 이상·git, 둘 다 무료) · 음성·채팅방이 기록을 **올리려면** 쓰기 되는 GitHub 연결(Claude 기본 연결은 읽기만 됨 → 그 방은 이어받기만)
2. **설치:** AI에게 이 폴더를 주고 **"설치해"**(파이썬·git 없으면 AI가 깔아 줌) · AI 없이: `setup-windows.cmd` / `setup-mac.command` 더블클릭 → 기록 폴더 끌어다 놓기
3. **습관:** 음성·채팅방 기록이 GitHub에 올라가야 다른 방이 압니다(설치 때 넣는 지침이 알아서 올리게 함)
4. **끝.** 새 방이 열리면 마지막으로 일한 곳부터 이어받습니다. 지우려면 AI에게 **"지워"**(기록은 남김)

통화로 말하면 PC가 일하는 예전 도구(voicecall-to-code 브리지)는 [bridge/](bridge/README.md) 폴더에 그대로 있습니다.

더 알고 싶으면 → [DETAILS.md](DETAILS.md) · 무료(MIT) · 버그·불편한 점·원하는 기능은 무엇이든 **Issues**에 남겨 주세요(고쳐서 다시 배포합니다)

---

![Trinity VCD demo](assets/demo-en.gif)

**Connects your AI rooms (voice, chat, cloud, PC coding agent) so a new room continues from wherever you worked last.**

1. **Needs:** a GitHub account (sign up only if you have none) · **a PC or a Mac** (Python 3.8+ and git, both free) · for voice/chat rooms to **save** notes, a GitHub connection that can write (Claude's built-in GitHub connection is read-only, so those rooms can only read)
2. **Install:** give this folder to your AI agent and say **"install this"** (it installs Python / git if missing) · without an AI: double-click `setup-windows.cmd` / `setup-mac.command` and drag your notes folder in
3. **Habit:** notes from voice/chat rooms must reach GitHub (the room rule added at install does it for you)
4. **Done.** Every new room starts from the latest place. To remove it, tell your AI **"uninstall this"** (your notes stay).

The earlier tool (talk on a call, your PC does the work: the voicecall-to-code bridge) is still in [bridge/](bridge/README.md).

More → [DETAILS.md](DETAILS.md) · Free (MIT) · Bugs, annoyances, wishes: anything goes in **Issues** (we fix and re-release) · Other languages: ask your AI to explain this page.
