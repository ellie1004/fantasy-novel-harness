# 🏗️ Fantasy Novel Harness Engineering System
# 삽화가 포함된 판타지 소설 자동 집필 시스템

> **하네스 엔지니어링(Harness Engineering)**: AI 에이전트의 행동을 '제안(Suggestion)'이 아닌 '기계적 강제(Mechanical Enforcement)'로 제어하는 시스템 설계 방법론.
> CLAUDE.md는 에이전트에게 방향성을 제시하는 **제안**이며, 절대 어겨서는 안 되는 규칙은 Hooks·Linter·CI/CD로 강제한다.

---

## 📌 프로젝트 개요

이 프로젝트는 사용자가 자유롭게 작성한 판타지 소설 원고(또는 아이디어)를 입력하면, AI 에이전트가 다음을 자동으로 수행하는 **엔드투엔드 소설 집필 시스템**이다:

1. **원고 분석** → 세계관·캐릭터·플롯을 구조화
2. **10단계 집필 워크플로우** → 체계적 소설 완성
3. **삽화 자동 생성** → 주요 장면을 일러스트레이션으로 시각화
4. **최종 출력** → 삽화가 포함된 완성 소설 (.docx / .md / .pdf)

**누구나** 이 레포를 클론하고 Claude Code 또는 Cursor CLI에서 실행하면, 한 권의 멋진 삽화 판타지 소설을 만들 수 있다.

---

## 🗂️ 프로젝트 구조

```
fantasy-novel-harness/
├── CLAUDE.md                          # ← 지금 이 파일 (에이전트 제안)
├── AGENTS.md                          # 멀티 에이전트 역할 정의
├── .claude/
│   └── settings.json                  # 훅 설정 (기계적 강제)
├── .cursor/
│   └── rules/
│       ├── novel-workflow.mdc         # Cursor용 소설 집필 규칙
│       └── illustration.mdc          # Cursor용 삽화 생성 규칙
├── hooks/
│   ├── pre-write-validator.sh         # PreToolUse: 집필 전 일관성 검증
│   ├── post-write-quality.sh          # PostToolUse: 산문 품질 자동 체크
│   ├── illustration-guard.sh          # PreToolUse: 삽화 프롬프트 검증
│   └── stop-final-check.sh            # Stop: 최종 완성도 체크
├── scripts/
│   ├── analyze-manuscript.py          # 원고 분석 스크립트
│   ├── generate-illustration.py       # 삽화 생성 스크립트
│   ├── consistency-checker.py         # 일관성 검증 스크립트
│   ├── prose-diagnostics.py           # 산문 진단 스크립트
│   └── build-novel.py                 # 최종 소설 빌드 스크립트
├── templates/
│   ├── world-bible.md                 # 세계관 바이블 템플릿
│   ├── character-sheet.md             # 캐릭터 시트 템플릿
│   ├── voice-dna.md                   # 음성 DNA 카드 템플릿
│   ├── plot-outline.md                # 플롯 아웃라인 템플릿
│   ├── prose-profile.md               # 문체 프로필 템플릿
│   ├── chapter-draft.md               # 챕터 초안 템플릿
│   └── illustration-spec.md           # 삽화 스펙 템플릿
├── output/
│   ├── drafts/                        # 챕터별 초안
│   ├── illustrations/                 # 생성된 삽화 이미지
│   ├── design-docs/                   # 세계관·캐릭터·플롯 문서
│   └── final/                         # 최종 완성본
├── input/
│   └── manuscript.md                  # 사용자 원고 입력 위치
├── tests/
│   ├── test-consistency.py            # 일관성 테스트
│   ├── test-prose-quality.py          # 산문 품질 테스트
│   └── test-illustration-spec.py      # 삽화 스펙 테스트
├── package.json                       # Node.js 의존성
├── requirements.txt                   # Python 의존성
├── LICENSE                            # MIT License
└── README.md                          # 사용 가이드
```

---

## 🎯 에이전트 역할 분담 (멀티 에이전트 아키텍처)

### Agent 1: 📖 스토리 아키텍트 (Story Architect)
- **담당**: 원고 분석, 세계관·캐릭터·플롯 구조화
- **산출물**: world-bible.md, characters.md, voice-dna.md, plot-outline.md
- **규칙**: 원고에 이미 존재하는 요소를 **최대한 존중**하고, 빈 부분만 설계로 채운다

### Agent 2: ✍️ 산문 작가 (Prose Writer)
- **담당**: 문체 설정, 챕터별 집필, 리라이팅
- **산출물**: prose-profile.md, chapter-XX-draft.md, chapter-XX-revised.md
- **규칙**: 문체 프로필과 음성 DNA를 반드시 적용하며, 장면마다 최소 3가지 감각 묘사 포함

### Agent 3: 🎨 일러스트레이터 (Illustrator)
- **담당**: 주요 장면 선정, 삽화 스펙 작성, 이미지 생성
- **산출물**: illustration-spec.md, illustrations/*.svg (또는 *.png)
- **규칙**: 세계관 바이블의 시각적 설정을 엄격히 준수. 캐릭터 외모 일관성 유지

### Agent 4: 🔍 품질 감사자 (Quality Auditor)
- **담당**: 산문 진단, 베타 리더 시뮬레이션, 일관성 검증
- **산출물**: prose-diagnostics-report.md, beta-reader-report.md
- **규칙**: 다른 에이전트가 작성한 결과물을 **독립적으로 검증**. 긴급 이슈 발견 시 해당 에이전트에게 수정 요청

---

## 📋 10단계 집필 워크플로우

> 이 워크플로우는 Brandon Sanderson의 세계관 설계법, Joseph Campbell의 영웅의 여정, Lisa Cron의 캐릭터 미신(Misbelief) 프레임워크를 통합한 것이다.

### Phase 1: 원고 분석 및 구조화 (신규 단계)

사용자가 `input/manuscript.md`에 원고를 넣으면, 에이전트가 다음을 자동으로 추출한다:

```
[원고 분석 프로세스]
input/manuscript.md
  ↓
scripts/analyze-manuscript.py
  ↓
┌─────────────────────────────────┐
│ 자동 추출 항목                    │
│ • 세계관 키워드 및 설정            │
│ • 등장인물 목록 및 관계            │
│ • 플롯 흐름 (기승전결)            │
│ • 마법/특수 능력 체계              │
│ • 핵심 갈등 구조                  │
│ • 장르·톤·분위기                  │
│ • 시점 및 화자                    │
│ • 기존 복선 및 미해결 요소         │
└─────────────────────────────────┘
  ↓
output/design-docs/analysis-report.md
```

**분석 완료 후**, 사용자에게 분석 결과를 보여주고 확인을 받은 뒤 Step 1로 진행한다.
사용자의 원고가 없으면(아이디어만 제시) Step 1부터 처음부터 시작한다.

### Step 1: 세계관 설계 (World Architecture)
- **입력**: 원고 분석 결과 또는 사용자 아이디어
- **작업**: 지리·사회·역사·문화 설계
- **산출물**: `output/design-docs/world-bible.md`
- **검증 훅**: 세계관 내부 모순 체크

### Step 2: 마법 체계 설계 (Magic System Design)
- **입력**: 세계관 + 원고의 마법 요소
- **작업**: Sanderson의 마법 법칙 적용, 원천·한계·대가 설계
- **산출물**: `output/design-docs/magic-system.md`
- **검증 훅**: 마법 규칙 일관성 체크

### Step 3: 캐릭터 창조 (Character Creation)
- **입력**: 원고의 등장인물 + 아키타입 체크리스트
- **작업**: 캐릭터 시트 (외면·내면·미신·성장 아크)
- **산출물**: `output/design-docs/characters.md`
- **검증 훅**: 캐릭터 간 역할 중복 체크

### Step 3B: 대화 음성 DNA 설계
- **입력**: 캐릭터 시트
- **작업**: 7차원 음성 DNA (어휘·호흡·습관어·감정·유머·전략·마커)
- **산출물**: `output/design-docs/voice-dna.md`
- **검증 훅**: 교차 구분 테스트 (대사만으로 캐릭터 식별 가능 여부)

### Step 4: 플롯 아키텍처 (Plot Architecture)
- **입력**: 세계관 + 캐릭터 + 원고의 스토리 흐름
- **작업**: 8단계 서사 구조, 서브플롯 매트릭스, 챕터 아웃라인
- **산출물**: `output/design-docs/plot-outline.md`
- **검증 훅**: 복선 배치/회수 추적표 자동 생성

### Step 5: 문체 프로필 설정
- **입력**: 장르 + 사용자 선호 + 참조 작가
- **작업**: 대화 비율, 문장 길이, 묘사 밀도, 어휘 수준 결정
- **산출물**: `output/design-docs/prose-profile.md`

### Step 6: 챕터 집필
- **입력**: 모든 설계 문서 + 문체 프로필 + 음성 DNA
- **작업**: 챕터별 초안 작성 (감각 묘사, 복선, 긴장-이완 리듬)
- **산출물**: `output/drafts/chapter-XX-draft.md`
- **검증 훅**: 장면당 감각 3종 이상 포함 여부 자동 체크

### 🎨 Step 6.5: 삽화 장면 선정 및 생성 (신규 단계)
- **입력**: 각 챕터 초안 + 세계관 바이블 + 캐릭터 시트
- **작업**:
  1. **장면 선정**: 챕터당 1~2개의 핵심 장면 자동 선정
     - 선정 기준: 감정 임팩트, 시각적 드라마, 세계관 매력도, 캐릭터 결정적 순간
  2. **삽화 스펙 작성**: 각 장면의 시각 구성 설계
     ```
     [삽화 스펙 구조]
     - 장면 ID: chapter-03-scene-02
     - 제목: "첫 번째 마법의 각성"
     - 등장 캐릭터: [이름, 외모 참조 → characters.md]
     - 배경: [장소, 시간대, 날씨 → world-bible.md]
     - 핵심 액션: "주인공이 양손에서 푸른 불꽃을 일으키는 순간"
     - 감정 톤: 경이 + 두려움
     - 구도: 로우 앵글, 주인공을 올려다보는 시점
     - 색감 팔레트: [딥네이비, 일렉트릭블루, 앰버골드]
     - 스타일 레퍼런스: "수채화 + 디지털 페인팅 혼합"
     ```
  3. **이미지 생성**: SVG/HTML 기반 일러스트레이션 또는 외부 이미지 생성 API 연동
- **산출물**: `output/illustrations/chapter-XX-scene-XX.svg` (또는 .png)
- **검증 훅**: 캐릭터 외모·세계관 설정과의 일관성 체크

### Step 7: 산문 진단
- **입력**: 챕터 초안
- **작업**: 대화-서술 균형, 문장 리듬, 감각 밀도, 동사 강도, 클리셰, Info-dump 진단
- **산출물**: 산문 진단 리포트 (대화창 텍스트)

### Step 8: 리라이팅
- **입력**: 초안 + 산문 진단 리포트
- **작업**: 5가지 점검 (서사 일관성, 감정 곡선, 문장 품질, 대화 품질, 페이싱)
- **산출물**: `output/drafts/chapter-XX-revised.md`

### Step 9: 베타 리더 시뮬레이션
- **입력**: 수정본
- **작업**: 5명 페르소나 (장르 매니아·캐주얼 리더·문학 비평가·10대 독자·출판 편집자) 리딩
- **산출물**: 베타 리더 시뮬레이션 리포트
- **판정**: 긴급/높음 이슈 → Step 8로 회귀

### Step 10: 최종 빌드
- **입력**: 수정 완료된 모든 챕터 + 삽화
- **작업**:
  1. 제목·챕터 제목 확정
  2. 맞춤법·일관성 최종 검토
  3. 복선 체크리스트 최종 확인
  4. 삽화 배치 (각 챕터의 적절한 위치)
  5. 최종 소설 파일 빌드
- **산출물**:
  - `output/final/[소설제목]-final.docx` (삽화 포함 완성본)
  - `output/final/[소설제목]-final.md` (마크다운 버전)
  - `output/final/[소설제목]-final.pdf` (PDF 버전)
  - `output/design-docs/` (모든 설계 문서 아카이브)

---

## 🔧 하네스 엔지니어링: 훅 설정

> **핵심 원칙**: CLAUDE.md는 '제안', 훅은 '강제'. 아래 훅은 에이전트가 규칙을 벗어나지 못하도록 기계적으로 제어한다.

### Hook 1: PreToolUse — 집필 전 일관성 검증

파일 수정(Write/Edit) 전에 세계관·캐릭터·마법 체계와의 일관성을 자동 검증한다.
일관성 위반이 발견되면 수정을 차단하고 에이전트에게 알린다.

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Write|Edit",
        "hooks": [
          {
            "type": "command",
            "command": "bash hooks/pre-write-validator.sh"
          }
        ]
      }
    ]
  }
}
```

**검증 항목:**
- 캐릭터 이름·외모 표기 일관성
- 마법 체계 규칙 위반 여부
- 세계관 지리·문화 설정 모순
- 시간선(타임라인) 논리 오류
- 금지 패턴(Info-dump, 클리셰) 사전 탐지

### Hook 2: PostToolUse — 산문 품질 자동 체크

챕터 파일이 수정될 때마다 자동으로 산문 품질을 측정한다.

```json
{
  "PostToolUse": [
    {
      "matcher": "Write|Edit",
      "hooks": [
        {
          "type": "command",
          "command": "bash hooks/post-write-quality.sh"
        }
      ]
    }
  ]
}
```

**자동 측정 항목:**
- 대화 비율 (문체 프로필 기준 범위 이내인지)
- 평균 문장 길이 (장르 기준 범위 이내인지)
- 감각 묘사 다양성 (시·청·촉·후·미각 중 3종 이상)
- 약한 동사 비율 (이다/있다/하다 과다 사용)
- 중복 표현 빈도

### Hook 3: PreToolUse — 삽화 프롬프트 검증

삽화 관련 파일 생성 전에 캐릭터·세계관 설정과의 일관성을 체크한다.

```json
{
  "PreToolUse": [
    {
      "matcher": "Write",
      "hooks": [
        {
          "type": "command",
          "command": "bash hooks/illustration-guard.sh"
        }
      ]
    }
  ]
}
```

### Hook 4: Stop — 최종 완성도 체크

에이전트가 작업을 끝내려 할 때 최종 완성도를 검증한다.

```json
{
  "Stop": [
    {
      "hooks": [
        {
          "type": "command",
          "command": "bash hooks/stop-final-check.sh"
        }
      ]
    }
  ]
}
```

**최종 검증 항목:**
- 모든 복선이 회수되었는지
- 삽화가 모든 챕터에 배치되었는지
- 캐릭터 이름 표기 통일
- 파일 구조 완전성 (빠진 산출물이 없는지)

---

## 🎨 삽화 시스템 상세

### 삽화 생성 방식 (3가지 옵션)

이 시스템은 사용자의 환경에 따라 3가지 삽화 생성 방식을 지원한다:

#### Option A: SVG 기반 일러스트레이션 (기본값, 외부 API 불필요)

HTML/CSS/SVG로 양식화된 일러스트레이션을 직접 생성한다.
별도의 API 키나 외부 서비스 없이 로컬에서 실행 가능하다.

```
[생성 프로세스]
illustration-spec.md → HTML/SVG 템플릿 → Puppeteer 캡처 → .png 파일
```

**장점**: 무료, 오프라인 가능, 스타일 일관성 높음
**한계**: 사실적 묘사보다는 양식화된(stylized) 일러스트 스타일

#### Option B: AI 이미지 생성 API 연동 (고품질)

DALL-E, Midjourney, Stable Diffusion 등의 API를 연동한다.

```
[생성 프로세스]
illustration-spec.md → 프롬프트 변환 → API 호출 → .png 다운로드
```

**설정 방법**: `.env` 파일에 API 키를 설정한다.
```
IMAGE_API=openai  # openai | stability | replicate
IMAGE_API_KEY=sk-xxxx
IMAGE_STYLE=watercolor-digital  # 스타일 프리셋
```

#### Option C: 수동 삽화 삽입

사용자가 직접 그린 삽화나 외부에서 생성한 이미지를 삽입한다.

```
output/illustrations/chapter-XX-scene-XX.png  ← 여기에 이미지 파일 배치
```

### 삽화 장면 선정 알고리즘

각 챕터에서 삽화로 만들 장면을 자동 선정하는 기준:

| 우선순위 | 기준 | 가중치 |
|---------|------|--------|
| 1 | 감정 임팩트 (클라이맥스, 반전, 감동 장면) | 30% |
| 2 | 시각적 드라마 (마법 발동, 전투, 풍경 전환) | 25% |
| 3 | 세계관 매력도 (독자가 '보고 싶어할' 장소/상황) | 20% |
| 4 | 캐릭터 결정적 순간 (각성, 선택, 변화) | 15% |
| 5 | 복선 시각화 (나중에 회수될 중요 단서) | 10% |

**챕터당 삽화 수 가이드:**
- 단편 소설 (5~10챕터): 챕터당 1장, 총 5~10장
- 장편 소설 (20~30챕터): 챕터당 0~1장, 총 15~20장
- 표지 일러스트: 1장 (별도 생성)

---

## 📝 집필 규칙 (에이전트 제안)

### 핵심 원칙

1. **Show, Don't Tell**: 감정을 직접 서술하지 않고 행동·대화·감각으로 보여준다
2. **감각의 층위**: 장면마다 최소 3가지 감각 (시·청·촉·후·미)
3. **일상과 마법의 융합**: 모든 마법적 장면에 인간적 감정의 닻(anchor)
4. **캐릭터 고유 목소리**: 대사만으로 누가 말했는지 알 수 있어야 한다
5. **복선과 보상**: 모든 복선은 반드시 회수. 물건·대사·행동 복선
6. **긴장과 이완의 리듬**: 긴장 → 이완 → 긴장을 번갈아 배치

### 금지 패턴

에이전트는 다음 패턴을 **절대** 생성하지 않는다:

- ❌ "그는 슬펐다" 류의 직접 감정 서술
- ❌ "말할 필요도 없이~" 류의 메타 서술
- ❌ "As You Know, Bob" 패턴 (독자를 위한 억지 설명 대사)
- ❌ 3문장 이상의 연속 설명 블록 (Info-dump)
- ❌ "눈이 [보석 이름]처럼 빛났다" 류의 판타지 클리셰
- ❌ 동일 어미("~했다")의 4회 이상 연속 사용
- ❌ 캐릭터 음성 DNA에서 벗어난 대사

### 삽화 연계 규칙

- 삽화가 삽입될 장면은 **특히 상세한 시각 묘사**를 포함한다
- 삽화 직전 문단과 삽화의 시각적 내용이 **정확히 일치**해야 한다
- 삽화 직후 문단에서 삽화에 묘사된 내용을 **중복 서술하지 않는다**

---

## 🚀 실행 방법 (Quick Start)

### 1. 레포지토리 클론 및 의존성 설치

```bash
git clone https://github.com/[your-username]/fantasy-novel-harness.git
cd fantasy-novel-harness
npm install
pip install -r requirements.txt
```

### 2. 원고 준비

이미 작성한 원고가 있다면 `input/manuscript.md`에 넣는다.
아이디어만 있다면 `input/manuscript.md`에 아이디어를 간단히 적는다.

```markdown
# 나의 판타지 소설 아이디어

## 세계관
현대 부산을 배경으로 한 어반 판타지. AI 시대에 영성이 가장 강력한 힘이 되는 세계.

## 주인공
...

## 핵심 갈등
...
```

### 3. Claude Code로 실행

```bash
# Claude Code에서 프로젝트 열기
cd fantasy-novel-harness
claude

# 첫 번째 명령: 원고 분석 시작
> "input/manuscript.md를 분석하고 10단계 워크플로우를 시작해줘"
```

### 4. Cursor CLI로 실행

```bash
# Cursor에서 프로젝트 열기
cursor fantasy-novel-harness/

# Cursor Agent 모드에서:
> "CLAUDE.md의 워크플로우에 따라 input/manuscript.md를 분석하고 소설 집필을 시작해줘"
```

### 5. 단계별 진행 또는 한 번에 실행

```
# 한 단계씩 확인하며 진행 (기본값)
> "Step 1부터 시작해줘"

# 전체를 한 번에 실행 (사용자 확인 없이 연속 진행)
> "끝까지 진행해줘"
```

---

## ⚙️ 설정 커스터마이징

### 장르 프리셋

`.claude/settings.json`에서 장르 프리셋을 선택할 수 있다:

| 프리셋 | 대화 비율 | 문장 길이 | 묘사 밀도 | 삽화 스타일 |
|--------|----------|----------|----------|-----------|
| `epic-fantasy` | 25~35% | 18~28단어 | 높음 | 수채화+유화 |
| `urban-fantasy` | 40~55% | 12~20단어 | 중간 | 만화+디지털 |
| `dark-fantasy` | 30~40% | 10~22단어 | 선택적 고밀도 | 다크 리얼리즘 |
| `ya-fantasy` | 35~50% | 12~20단어 | 중간 | 밝고 선명한 |
| `web-novel` | 45~60% | 8~18단어 | 낮음~중간 | 라이트노벨 |

### 삽화 수 설정

```json
{
  "illustration": {
    "perChapter": 1,
    "coverArt": true,
    "style": "watercolor-digital",
    "resolution": "1920x1080"
  }
}
```

---

## 🔬 품질 보증 체계

### 자동 테스트 (CI/CD 연동 가능)

```bash
# 일관성 테스트
python tests/test-consistency.py

# 산문 품질 테스트
python tests/test-prose-quality.py

# 삽화 스펙 검증 테스트
python tests/test-illustration-spec.py

# 전체 테스트
npm test
```

### 수동 품질 체크리스트

| # | 항목 | 확인 |
|---|------|------|
| 1 | 모든 복선이 회수되었는가? | ☐ |
| 2 | 캐릭터 이름·외모가 일관적인가? | ☐ |
| 3 | 마법 체계 규칙이 위반되지 않았는가? | ☐ |
| 4 | 각 챕터에 삽화가 배치되었는가? | ☐ |
| 5 | 삽화와 본문 묘사가 일치하는가? | ☐ |
| 6 | 베타 리더 긴급 이슈가 모두 해결되었는가? | ☐ |
| 7 | 맞춤법·띄어쓰기가 정확한가? | ☐ |

---

## 📚 참고 자료 및 이론적 배경

이 시스템의 설계는 다음 문헌과 방법론에 기반한다:

### 서사 이론
- Brandon Sanderson, *Sanderson's Laws of Magic* (BYU Creative Writing Lectures)
- Joseph Campbell, *The Hero with a Thousand Faces* (영웅의 여정 원형)
- Robert McKee, *Story: Substance, Structure, Style* (서사 구조론)
- Lisa Cron, *Story Genius* (2016) — 캐릭터 미신(Misbelief) 프레임워크

### 산문 기법
- Ben Blatt, *Nabokov's Favorite Word Is Mauve* (2017) — 베스트셀러 산문 패턴
- Constance Hale, *Sin and Syntax* (2013) — 산문 수준 글쓰기
- Ursula K. Le Guin, *Steering the Craft* (2015) — 판타지 산문의 리듬

### 대화 기법
- Robert McKee, *Dialogue* (2016) — 대화의 서사적 기능
- Sol Stein, *Stein on Writing* (1995) — 서브텍스트와 대화 기법

### 감정 및 독자 반응
- Angela Ackerman & Becca Puglisi, *The Emotion Thesaurus* (2nd ed., 2019)
- Andrew Reagan et al., "The Emotional Arcs of Stories" (2016, EPJ Data Science)
- Deborah Chester, *The Fantasy Fiction Formula* (2016) — 장르 공식과 독자 기대

### 세계관 설계
- Patricia C. Wrede, *Fantasy Worldbuilding Questions* (세계관 설계 체크리스트)

### 하네스 엔지니어링
- Anthropic, *Claude Code Hooks Reference* (2026) — PreToolUse/PostToolUse 훅 시스템
- Pixelmojo, "Claude Code Hooks: PreToolUse, PostToolUse & All 12 Events" (2026) — CI/CD 패턴

---

## 🤝 기여 방법 (Contributing)

1. 이 레포를 Fork한다
2. Feature 브랜치를 생성한다 (`git checkout -b feature/new-illustration-style`)
3. 변경사항을 커밋한다 (`git commit -m 'Add new illustration style'`)
4. 브랜치에 Push한다 (`git push origin feature/new-illustration-style`)
5. Pull Request를 생성한다

---

## 📄 라이선스

MIT License — 자유롭게 사용, 수정, 배포할 수 있다.
