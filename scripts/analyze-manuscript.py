#!/usr/bin/env python3
"""
scripts/analyze-manuscript.py
원고 자동 분석 스크립트 — 사용자 원고에서 세계관·캐릭터·플롯 요소를 추출한다.

사용법:
  python3 scripts/analyze-manuscript.py input/manuscript.md

산출물:
  output/design-docs/analysis-report.md

이 스크립트는 Phase 0(원고 분석) 단계에서 호출된다.
비개발자 안내: 이 스크립트는 원고의 텍스트를 읽어서 패턴을 찾아내는 프로그램입니다.
AI 에이전트가 자동으로 호출하므로 직접 실행할 필요는 없습니다.
"""

import sys
import re
import os
from pathlib import Path
from collections import Counter
from datetime import datetime


def read_manuscript(filepath):
    """원고 파일을 읽어들인다."""
    path = Path(filepath)
    if not path.exists():
        print(f"❌ 원고 파일을 찾을 수 없습니다: {filepath}", file=sys.stderr)
        sys.exit(1)
    return path.read_text(encoding="utf-8")


def extract_sections(content):
    """마크다운 헤딩 기반으로 섹션을 분리한다."""
    sections = {}
    current_heading = "서문"
    current_content = []

    for line in content.split("\n"):
        heading_match = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading_match:
            if current_content:
                sections[current_heading] = "\n".join(current_content).strip()
            current_heading = heading_match.group(2).strip()
            current_content = []
        else:
            current_content.append(line)

    if current_content:
        sections[current_heading] = "\n".join(current_content).strip()

    return sections


def extract_character_candidates(content):
    """원고에서 캐릭터 이름 후보를 추출한다 (고유명사 패턴)."""
    candidates = []

    # 한글 이름 패턴 (2~4글자, 첫 등장 시 주로 '은/는/이/가' 조사와 함께)
    korean_name_pattern = re.findall(r'([가-힣]{2,4})(?:은|는|이|가|을|를|의|에게|한테)', content)
    name_counts = Counter(korean_name_pattern)

    # 3회 이상 등장하는 이름 후보
    for name, count in name_counts.most_common(20):
        if count >= 3 and len(name) >= 2:
            # 일반 명사 필터링 (기초적)
            common_words = {
                "그것", "이것", "저것", "여기", "거기", "저기", "우리", "나는",
                "그녀", "그들", "모든", "다른", "어떤", "자신", "사람", "세상",
                "마법", "세계", "도시", "나라", "학교", "전쟁", "왕국"
            }
            if name not in common_words:
                candidates.append({"name": name, "mentions": count})

    # 영문 이름 패턴
    english_names = re.findall(r'\b([A-Z][a-z]{2,})\b', content)
    eng_counts = Counter(english_names)
    for name, count in eng_counts.most_common(10):
        if count >= 2:
            candidates.append({"name": name, "mentions": count})

    return candidates


def extract_locations(content):
    """원고에서 장소 후보를 추출한다."""
    location_patterns = [
        r'([가-힣]{2,6}(?:성|궁|탑|숲|산|강|마을|도시|왕국|대륙|섬|동굴|사원|학교|광장))',
        r'(?:에서|으로|에)\s+([가-힣]{2,8})',
    ]
    locations = []
    for pattern in location_patterns:
        found = re.findall(pattern, content)
        locations.extend(found)

    return list(set(locations))[:15]  # 상위 15개


def detect_magic_elements(content):
    """마법·초자연적 요소를 탐지한다."""
    magic_keywords = [
        "마법", "주문", "마나", "기운", "영력", "힘", "능력", "각성",
        "소환", "결계", "저주", "축복", "변신", "순간이동", "텔레포트",
        "정령", "드래곤", "엘프", "드워프", "마왕", "마족", "영혼",
        "지팡이", "마법진", "룬", "스크롤", "포션", "영약"
    ]
    found = []
    for kw in magic_keywords:
        count = content.count(kw)
        if count > 0:
            found.append({"keyword": kw, "count": count})

    return sorted(found, key=lambda x: x["count"], reverse=True)


def detect_genre_and_tone(content):
    """장르와 톤을 추정한다."""
    # 장르 키워드
    genre_scores = {
        "하이 판타지": 0,
        "어반 판타지": 0,
        "다크 판타지": 0,
        "YA 판타지": 0,
        "웹소설": 0,
    }

    # 하이 판타지 시그널
    high_fantasy = ["왕국", "기사", "드래곤", "엘프", "마왕", "용사", "대륙", "제국", "마법사"]
    for kw in high_fantasy:
        genre_scores["하이 판타지"] += content.count(kw)

    # 어반 판타지 시그널
    urban_fantasy = ["서울", "부산", "카페", "스마트폰", "지하철", "아파트", "학교", "현대", "도시"]
    for kw in urban_fantasy:
        genre_scores["어반 판타지"] += content.count(kw)

    # 다크 판타지 시그널
    dark_fantasy = ["피", "죽음", "복수", "어둠", "저주", "타락", "배신", "고통", "절망"]
    for kw in dark_fantasy:
        genre_scores["다크 판타지"] += content.count(kw)

    # YA 시그널
    ya_signals = ["학교", "친구", "첫사랑", "시험", "선생님", "동아리", "방학"]
    for kw in ya_signals:
        genre_scores["YA 판타지"] += content.count(kw)

    # 톤 분석
    bright_words = content.count("웃") + content.count("밝") + content.count("희망") + content.count("기쁨")
    dark_words = content.count("어둠") + content.count("슬픔") + content.count("고통") + content.count("죽")

    if bright_words > dark_words * 2:
        tone = "밝고 모험적"
    elif dark_words > bright_words * 2:
        tone = "어둡고 진지"
    else:
        tone = "균형 잡힌 (밝음과 어둠 공존)"

    # 가장 높은 점수의 장르
    top_genre = max(genre_scores, key=genre_scores.get)
    if genre_scores[top_genre] == 0:
        top_genre = "미확정 (사용자 지정 필요)"

    return top_genre, tone


def analyze_plot_structure(content):
    """기승전결 요소를 간이 분석한다."""
    total_len = len(content)
    if total_len == 0:
        return "원고가 비어 있습니다."

    # 문단 기반 구조 추정
    paragraphs = [p.strip() for p in content.split("\n\n") if p.strip()]
    total_paras = len(paragraphs)

    structure = {
        "총 글자수": total_len,
        "총 문단수": total_paras,
        "추정 챕터수": max(1, total_paras // 15),  # 대략 15문단 = 1챕터
        "대화 포함 문단": sum(1 for p in paragraphs if '"' in p or '"' in p),
    }

    return structure


def generate_report(manuscript_path, content, sections, characters, locations,
                    magic_elements, genre, tone, plot_structure):
    """분석 리포트를 생성한다."""
    now = datetime.now().strftime("%Y-%m-%d %H:%M")

    report = f"""# 📊 원고 분석 리포트

> 분석 대상: `{manuscript_path}`
> 분석 일시: {now}
> 이 리포트는 `scripts/analyze-manuscript.py`에 의해 자동 생성되었습니다.

---

## 1. 기본 정보

| 항목 | 결과 |
|------|------|
| **총 글자수** | {plot_structure.get('총 글자수', 0):,}자 |
| **총 문단수** | {plot_structure.get('총 문단수', 0)}개 |
| **추정 챕터수** | {plot_structure.get('추정 챕터수', 0)}개 |
| **대화 포함 문단** | {plot_structure.get('대화 포함 문단', 0)}개 |
| **추정 장르** | {genre} |
| **추정 톤** | {tone} |

---

## 2. 섹션 구조

원고에서 발견된 섹션(헤딩 기반):

"""
    for heading, sec_content in sections.items():
        preview = sec_content[:100].replace("\n", " ") + ("..." if len(sec_content) > 100 else "")
        report += f"- **{heading}**: {preview}\n"

    report += f"""
---

## 3. 캐릭터 후보 (자동 추출)

원고에서 3회 이상 등장하는 고유명사를 캐릭터 후보로 추출했습니다.

| # | 이름 | 등장 횟수 | 역할 (사용자 확인 필요) |
|---|------|----------|---------------------|
"""
    for i, char in enumerate(characters[:10], 1):
        report += f"| {i} | {char['name']} | {char['mentions']}회 | [미확정] |\n"

    if not characters:
        report += "| - | (캐릭터 이름을 자동 추출하지 못했습니다) | - | - |\n"

    report += f"""
---

## 4. 장소 후보 (자동 추출)

원고에서 발견된 장소 키워드:

"""
    if locations:
        for loc in locations:
            report += f"- {loc}\n"
    else:
        report += "- (장소를 자동 추출하지 못했습니다)\n"

    report += f"""
---

## 5. 마법·초자연 요소

"""
    if magic_elements:
        report += "| 키워드 | 등장 횟수 |\n|--------|----------|\n"
        for elem in magic_elements[:15]:
            report += f"| {elem['keyword']} | {elem['count']}회 |\n"
    else:
        report += "마법·초자연 요소가 감지되지 않았습니다.\n"

    report += f"""
---

## 6. 다음 단계 제안

위 분석 결과를 바탕으로 다음 Step을 진행합니다:

1. **Step 1 (세계관 설계)**: 추출된 장소와 배경 정보를 기반으로 세계관을 체계화합니다
2. **Step 2 (마법 체계)**: 추출된 마법 요소를 Sanderson의 마법 법칙에 맞게 설계합니다
3. **Step 3 (캐릭터)**: 추출된 캐릭터 후보를 기반으로 캐릭터 시트를 작성합니다
4. **Step 4 (플롯)**: 원고의 스토리 흐름을 8단계 서사 구조로 정리합니다

> ⚠️ **사용자 확인 필요**: 위 분석 결과가 원고의 의도와 맞는지 확인해 주세요.
> 수정할 부분이 있으면 알려주시고, 맞다면 "Step 1로 진행해줘"라고 말씀해 주세요.
"""

    return report


def main():
    if len(sys.argv) < 2:
        print("사용법: python3 scripts/analyze-manuscript.py input/manuscript.md")
        sys.exit(1)

    manuscript_path = sys.argv[1]
    content = read_manuscript(manuscript_path)

    print(f"📖 원고 분석 시작: {manuscript_path}", file=sys.stderr)

    # 분석 실행
    sections = extract_sections(content)
    characters = extract_character_candidates(content)
    locations = extract_locations(content)
    magic_elements = detect_magic_elements(content)
    genre, tone = detect_genre_and_tone(content)
    plot_structure = analyze_plot_structure(content)

    # 리포트 생성
    report = generate_report(
        manuscript_path, content, sections, characters, locations,
        magic_elements, genre, tone, plot_structure
    )

    # 출력 디렉토리 생성
    output_dir = Path("output/design-docs")
    output_dir.mkdir(parents=True, exist_ok=True)

    # 리포트 저장
    output_path = output_dir / "analysis-report.md"
    output_path.write_text(report, encoding="utf-8")

    print(f"✅ 분석 완료: {output_path}", file=sys.stderr)
    print(report)


if __name__ == "__main__":
    main()
