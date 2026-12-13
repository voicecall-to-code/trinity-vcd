> 이 폴더는 예전 도구(voicecall-to-code 브리지)입니다. 새 도구 Trinity VCD는 [맨 위 README](../README.md)를 보세요. / This folder is the earlier bridge; the new Trinity VCD is in the [main README](../README.md).

# voicecall-to-code

**휴대폰으로 AI와 통화하며 말한 일을, 내 컴퓨터의 AI(Claude Code)가 알아서 받아서 해 주는 무료 프로그램입니다.**
*Say it on a voice call with Claude on your phone. Your PC's Claude Code picks it up and does it. Free.*

![사용 모습](../assets/voicecall-demo-ko.gif)

```
📱 휴대폰 음성 통화 ──적음──▶ GitHub 'inbox.md' ──1분마다 확인──▶ 💻 내 PC의 Claude Code가 처리
        ▲                                                               │
        └────── "답장 읽어 줘" ◀── GitHub 'replies.md' ◀──결과 적음───────┘
```

---

## 이런 분께 좋아요

- 운전 중·이동 중에 떠오른 일을 **말로** 시켜 두고 싶은 분
- 휴대폰 Claude 음성 대화는 내 컴퓨터 파일을 못 보고, 컴퓨터의 Claude Code는 휴대폰에서 말로 대화가 안 돼서 **둘이 따로 노는 게 불편했던 분**

## 쉬운 사용법 (3단계)

### 1단계 — 가장 쉬운 방법: AI에게 설치를 맡기세요
컴퓨터의 Claude Code에 이 한 줄을 붙여 넣으면, AI가 [SETUP-FOR-AI.md](SETUP-FOR-AI.md)를 읽고 알아서 설치·설정·시험까지 합니다.

```
https://github.com/voicecall-to-code/trinity-vcd 를 받아서 bridge/SETUP-FOR-AI.md 대로 설치해 줘
```

AI가 중간에 두 가지만 물어봅니다: ① 어느 비공개 GitHub 저장소를 우편함으로 쓸지 ② 휴대폰 알림을 켤지.

### 2단계 — 휴대폰 Claude에게 한 번만 알려 주기
휴대폰 Claude 앱 설정(개인 맞춤 지시)에 이렇게 적어 두세요:

```
내가 "컴퓨터로 보내" 하면, 할 일을 한 줄로 GitHub <내 저장소>의 inbox.md 맨 아래에 추가하고, 올라갔는지 확인해서 알려 줘.
내가 "답장 읽어 줘" 하면, 같은 저장소의 replies.md 마지막 몇 줄을 읽어 줘.
```
(휴대폰 Claude가 GitHub에 **쓸 수 있는** 연결이어야 합니다. 읽기만 되는 연결도 있으니, 처음에 "시험, 컴퓨터로 보내"로 inbox.md에 줄이 실제로 생기는지 꼭 확인하세요.)

### 3단계 — 쓰기
- 통화 중: **"내일 보고서 초안 만들어 놔, 컴퓨터로 보내"**
- 급하면 앞에 **"급"**: "급 오늘 회의 자료 표 고쳐, 컴퓨터로 보내" → 먼저 처리
- 나중에: **"답장 읽어 줘"** → 컴퓨터가 한 일을 읽어 줌

---

## 무엇이 들어 있나

| 파일 | 하는 일 |
|---|---|
| `bridge-watch.ps1` | Claude Code 방이 열려 있을 때: 우편함을 1분마다 보고 새 일이 오면 Claude를 깨움 |
| `bridge-run.ps1` | 방을 안 열어 둬도: 윈도우 작업 스케줄러가 5분마다 확인, 새 일이 있을 때만 Claude를 부름 |
| `bridge-reply.ps1` | 처리 결과를 `replies.md`에 한 줄로 남김 |
| `bridge-ai.ps1` | **AI끼리 검사**: Claude가 한 일을 Google Gemini(무료 구간)가 한 번 더 검사 |
| `bridge-common.ps1` | 공통 부품 |
| `SETUP-FOR-AI.md` | AI가 읽고 알아서 설치하는 안내서 |

## 추가 기능 (모두 무료)

- **휴대폰 알림** — 무료 앱 ntfy(가입 없음)로 "새 일 2개 받음", "끝남" 알림. 주제 이름은 길고 아무도 모르게 정하세요(아는 사람은 누구나 볼 수 있음).
- **급한 일 먼저** — 줄 앞에 `급` 또는 `!`.
- **AI끼리 검사** — Gemini 무료 키(https://aistudio.google.com/app/apikey)를 본인이 만들어 `GEMINI_API_KEY`에 넣으면 됨. 그날 무료로 되는 모델을 자동으로 골라 씁니다.
- 돈 드는 곳 없음: GitHub(무료) · ntfy(무료) · 지금 쓰는 Claude 요금제 · Gemini 무료 구간.

## 꼭 알아 두세요 (안전)

- **우편함 저장소는 비공개로.** 파일에 적힌 줄은 "부탁"으로만 다룹니다. 돈 쓰기·게시·발송·삭제는 AI가 하지 않고 "주인 확인 대기"로 남깁니다.
- 기다리는 동안은 Claude 사용량이 들지 않습니다(작은 프로그램이 대신 기다림). 새 일이 왔을 때만 씁니다.
- Gemini 무료 구간으로 보낸 내용은 구글이 서비스 개선에 쓸 수 있습니다. **개인정보·고객 정보·회사 숫자는 보내지 마세요.**
- 컴퓨터가 켜져 있어야 합니다. 최대 1~5분 늦을 수 있습니다.
- 내 작업 폴더를 마음대로 바꾸지 않습니다(읽기는 `git fetch`·`git show`만, 답장 파일만 올림).

## 필요한 것
Windows 10/11 · PowerShell 5.1 이상 · git · Claude Code(데스크톱 앱 또는 CLI) · GitHub 비공개 저장소 1개

---

## English (short)

![How it works](../assets/voicecall-demo-en.gif)

1. Ask your PC's Claude Code: *"Clone https://github.com/voicecall-to-code/trinity-vcd and set it up following bridge/SETUP-FOR-AI.md."*
2. Tell your phone Claude (custom instructions): *"When I say 'send it to my PC', append the task as one line to inbox.md in <repo>; when I say 'read my replies', read the last lines of replies.md."*
3. Talk. Prefix `!` for urgent. Ask for replies later.

Extras, all free: phone push via ntfy, Gemini free-tier cross-check (`bridge-ai.ps1`), no-session mode via Task Scheduler (`bridge-run.ps1`). Keep the inbox repo private; risky actions (money, posting, sending, deleting) are never done automatically.

## 만든 곳 / Made by

<a href="https://namgang-spa.pages.dev"><img src="../assets/namgang-logo.png" alt="남강스파앤피트니스" height="48"></a>

김해 장유 **남강스파앤피트니스**가 직접 쓰려고 만들어 공개합니다. → https://namgang-spa.pages.dev
*Built and shared by a small hot-spring & fitness business in Gimhae, Korea.*

## 사용 조건 / License

**누구나 무료** — 개인·회사·사업 모두 무료로 쓰고, 고치고, 나눌 수 있습니다(MIT 허락서). 대신 위 저작권 줄은 지우지 말아 주세요.
*Free for everyone, including commercial use, under the [MIT License](LICENSE).*