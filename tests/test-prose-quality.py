#!/usr/bin/env python3
"""
tests/test-prose-quality.py
산문 품질 테스트 — 챕터의 산문 품질 기준 충족 여부를 확인한다.
"""

import sys
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
DRAFTS_DIR = PROJECT_ROOT / "output" / "drafts"


def test_no_info_dump(content, filename):
    """Info-dump (4문장 이상 연속 서술) 탐지."""
    lines = content.split("\n")
    consecutive = 0
    violations = 0

    for line in lines:
        line = line.strip()
        if not line:
            consecutive = 0
            continue
        is_dialogue = '"' in line or '"' in line
        if not is_dialogue and len(line) > 60:
            consecutive += 1
            if consecutive >= 4:
                violations += 1
        else:
            consecutive = 0

    if violations > 0:
        print(f"  ⚠️  {filename}: Info-dump 의심 {violations}건")
        return False
    return True


def test_sensory_diversity(content, filename):
    """감각 묘사 다양성 (3종 이상) 확인."""
    senses = {
        "시각": r'빛|색|그림자|어둠|밝|보이|눈앞',
        "청각": r'소리|울림|속삭|비명|들리|귓가',
        "촉각": r'차가|따뜻|거칠|부드|저린|촉감|만지',
        "후각": r'냄새|향|악취|풍기|코끝',
        "미각": r'맛|쓴|달|짠|입안',
    }

    found = sum(1 for pattern in senses.values() if re.search(pattern, content))

    if found < 3:
        print(f"  ⚠️  {filename}: 감각 묘사 {found}/5종 (권장: 3종 이상)")
        return False
    return True


def test_no_cliche_overuse(content, filename):
    """심각한 클리셰 남용 확인."""
    cliches = [
        (r'눈이?\s*(?:사파이어|에메랄드|루비|다이아몬드)처럼', "보석 비유"),
        (r'심장이?\s*(?:터질\s*것\s*같|두근거리|쿵쾅)', "심장 묘사"),
    ]

    issues = []
    for pattern, name in cliches:
        count = len(re.findall(pattern, content))
        if count >= 3:
            issues.append(f"{name} {count}회")

    if issues:
        print(f"  ⚠️  {filename}: 클리셰 남용 — {', '.join(issues)}")
        return False
    return True


def main():
    print("=" * 50)
    print("📊 산문 품질 테스트 실행")
    print("=" * 50)

    if not DRAFTS_DIR.exists():
        print("\n⏭️  SKIP: output/drafts 디렉토리가 없습니다")
        sys.exit(0)

    chapters = sorted(DRAFTS_DIR.glob("chapter-*-*.md"))
    if not chapters:
        print("\n⏭️  SKIP: 챕터 파일이 없습니다")
        sys.exit(0)

    total_tests = 0
    passed_tests = 0

    for chapter_path in chapters:
        content = chapter_path.read_text(encoding="utf-8")
        filename = chapter_path.name
        print(f"\n--- {filename} ---")

        tests = [
            test_no_info_dump(content, filename),
            test_sensory_diversity(content, filename),
            test_no_cliche_overuse(content, filename),
        ]

        total_tests += len(tests)
        passed_tests += sum(tests)

    print(f"\n{'=' * 50}")
    print(f"결과: {passed_tests}/{total_tests} 통과")

    if passed_tests == total_tests:
        print("✅ 모든 산문 품질 테스트 통과!")
    else:
        print("⚠️  일부 품질 이슈가 발견되었습니다. 리라이팅(Step 8)에서 개선하세요.")

    sys.exit(0)


if __name__ == "__main__":
    main()
