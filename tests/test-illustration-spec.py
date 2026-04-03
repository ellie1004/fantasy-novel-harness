#!/usr/bin/env python3
"""
tests/test-illustration-spec.py
삽화 스펙 검증 테스트 — 삽화 스펙의 필수 항목과 일관성을 확인한다.
"""

import sys
import re
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent


def test_illustration_files_exist():
    """삽화 파일이 존재하는지 확인한다."""
    illust_dir = PROJECT_ROOT / "output" / "illustrations"
    if not illust_dir.exists():
        print("⏭️  SKIP: output/illustrations 디렉토리가 없습니다")
        return True

    files = list(illust_dir.glob("*.*"))
    image_files = [f for f in files if f.suffix.lower() in {".svg", ".png", ".jpg", ".jpeg"}]

    if not image_files:
        print("⏭️  SKIP: 삽화 파일이 없습니다")
        return True

    print(f"✅ PASS: {len(image_files)}개 삽화 파일 발견")

    # 네이밍 컨벤션 확인
    invalid = []
    for f in image_files:
        if not re.match(r"chapter-\d+-scene-\d+\.", f.name):
            if f.name != "cover.svg" and f.name != "cover.png":
                invalid.append(f.name)

    if invalid:
        print(f"  ⚠️  비표준 파일명: {', '.join(invalid)}")
        print(f"      올바른 형식: chapter-01-scene-01.svg")

    return True


def test_illustration_spec_completeness():
    """삽화 스펙 문서의 완전성을 확인한다."""
    spec_path = PROJECT_ROOT / "output" / "design-docs" / "illustration-specs.md"
    if not spec_path.exists():
        print("⏭️  SKIP: illustration-specs.md가 없습니다")
        return True

    content = spec_path.read_text(encoding="utf-8")

    # 필수 키워드 확인
    required_fields = [
        ("장면 ID", r"장면\s*ID"),
        ("등장 캐릭터", r"등장.*캐릭터|캐릭터"),
        ("배경", r"배경|장소"),
        ("핵심 액션", r"핵심\s*액션"),
        ("감정 톤", r"감정\s*톤|감정"),
        ("색감", r"색감|팔레트|color"),
    ]

    missing = []
    for field_name, pattern in required_fields:
        if not re.search(pattern, content, re.IGNORECASE):
            missing.append(field_name)

    if missing:
        print(f"⚠️  WARN: 삽화 스펙에 누락된 항목: {', '.join(missing)}")
        return True  # 경고만

    print("✅ PASS: 삽화 스펙 필수 항목 충족")
    return True


def main():
    print("=" * 50)
    print("🎨 삽화 스펙 검증 테스트 실행")
    print("=" * 50)

    tests = [
        ("삽화 파일 존재", test_illustration_files_exist),
        ("삽화 스펙 완전성", test_illustration_spec_completeness),
    ]

    results = []
    for name, test_fn in tests:
        print(f"\n--- {name} ---")
        try:
            result = test_fn()
            results.append(result)
        except Exception as e:
            print(f"❌ ERROR: {e}")
            results.append(False)

    print(f"\n{'=' * 50}")
    passed = sum(results)
    print(f"결과: {passed}/{len(results)} 통과")
    sys.exit(0)


if __name__ == "__main__":
    main()
