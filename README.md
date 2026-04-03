# 🏗️ Fantasy Novel Harness Engineering System

> **삽화가 포함된 판타지 소설을 AI 에이전트가 자동으로 완성하는 시스템**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

---

## ✨ 이 프로젝트가 하는 일

1. 📝 사용자의 원고(또는 아이디어)를 **자동 분석**하여 세계관·캐릭터·플롯을 구조화합니다
2. ✍️ **10단계 워크플로우**로 체계적으로 소설을 완성합니다
3. 🎨 주요 장면을 **자동으로 삽화 생성**합니다
4. 📖 삽화가 포함된 **완성 소설 파일(.docx/.pdf/.md)**을 출력합니다

**비개발자도** 이 레포를 클론하고 Claude Code나 Cursor에서 실행하기만 하면, 한 권의 멋진 판타지 소설이 완성됩니다.

---

## 🚀 빠른 시작 (Quick Start)

### 필요한 것
- [Claude Code](https://code.claude.com) 또는 [Cursor](https://cursor.com) (하나만 있으면 됩니다)
- Node.js 18+ (삽화 생성 및 .docx 빌드에 필요)
- Python 3.10+ (품질 검증 스크립트에 필요)

### 1단계: 레포 클론

```bash
git clone https://github.com/[your-username]/fantasy-novel-harness.git
cd fantasy-novel-harness
```

### 2단계: 의존성 설치

```bash
npm install
pip install -r requirements.txt
```

### 3단계: 원고 준비

`input/manuscript.md` 파일에 여러분의 이야기를 넣으세요.

**이미 작성한 원고가 있다면**: 그대로 복사해서 넣으세요.

**아이디어만 있다면**: 아래처럼 간단히 적으세요.

```markdown
# 나의 판타지 소설

## 세계관
현대 서울을 배경으로 한 어반 판타지

## 주인공
평범한 대학생이 어느 날 고대 마법의 힘을 깨닫게 된다

## 핵심 갈등
현대 사회에 숨어 사는 마법사 세력과 이들을 제거하려는 비밀 조직의 대립
```

### 4단계: 실행

**Claude Code 사용 시:**
```bash
claude
> "input/manuscript.md를 분석하고 10단계 워크플로우를 시작해줘"
```

**Cursor 사용 시:**
Cursor에서 이 폴더를 열고, Agent 모드에서:
```
CLAUDE.md의 워크플로우에 따라 소설 집필을 시작해줘
```

### 5단계: 진행 방식 선택

```
# 한 단계씩 확인하며 진행 (추천)
> "Step 1부터 시작해줘"

# 전체 자동 실행
> "끝까지 진행해줘"
```

---

## 📁 프로젝트 구조

```
fantasy-novel-harness/
├── CLAUDE.md              # AI 에이전트 지침서 (핵심!)
├── AGENTS.md              # 멀티 에이전트 역할 정의
├── .claude/settings.json  # 하네스 훅 설정
├── .cursor/rules/         # Cursor 전용 규칙
├── hooks/                 # 자동 품질 검증 훅 스크립트
├── scripts/               # 분석·검증 Python 스크립트
├── templates/             # 각종 설계 문서 템플릿
├── input/                 # 사용자 원고 입력
└── output/                # 모든 산출물
    ├── design-docs/       # 세계관·캐릭터·플롯 설계
    ├── drafts/            # 챕터별 초안·수정본
    ├── illustrations/     # 자동 생성 삽화
    └── final/             # 최종 완성본
```

---

## 🔧 하네스 엔지니어링이란?

이 프로젝트의 핵심 개념입니다.

- **CLAUDE.md** = AI에게 주는 **제안** (방향성, 가이드라인)
- **Hooks** = AI를 기계적으로 **강제**하는 안전장치

| 계층 | 역할 | 예시 |
|------|------|------|
| CLAUDE.md (제안) | 워크플로우, 문체 가이드 | "장면마다 3가지 감각 묘사를 포함하세요" |
| PreToolUse 훅 (강제) | 집필 전 일관성 검증 | 설계 문서 없이 챕터 작성 시도 → 차단 |
| PostToolUse 훅 (강제) | 집필 후 품질 측정 | 약한 동사 과다 사용 → 경고 |
| Stop 훅 (강제) | 완료 전 최종 검증 | 누락된 삽화/복선 → 알림 |

AI가 규칙을 '잊어버려도', 훅이 기계적으로 잡아줍니다.

---

## 🎨 삽화 시스템

3가지 방식을 지원합니다:

| 방식 | 설명 | API 키 필요 | 품질 |
|------|------|-----------|------|
| **SVG 기반** (기본) | HTML/SVG로 양식화된 일러스트 생성 | ❌ | ★★★☆☆ |
| **AI API 연동** | DALL-E/Stable Diffusion 등 | ✅ | ★★★★★ |
| **수동 삽입** | 직접 그린 삽화 배치 | ❌ | 사용자 역량 |

---

## 📚 이론적 배경

이 시스템은 검증된 서사 이론에 기반합니다:

- **Brandon Sanderson의 마법 법칙** — 마법 체계 설계
- **Joseph Campbell의 영웅의 여정** — 플롯 구조
- **Lisa Cron의 Story Genius** — 캐릭터 미신(Misbelief) 프레임워크
- **Robert McKee의 Story/Dialogue** — 서사 구조와 대화 기법
- **Anthropic Claude Code Hooks** — 하네스 엔지니어링 구현

---

## 🤝 기여하기

Pull Request를 환영합니다!

1. Fork
2. `git checkout -b feature/amazing-feature`
3. `git commit -m 'Add amazing feature'`
4. `git push origin feature/amazing-feature`
5. Pull Request 생성

---

## 📄 라이선스

MIT License — 자유롭게 사용하세요.
