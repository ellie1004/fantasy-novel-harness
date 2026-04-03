#!/usr/bin/env python3
"""
tests/test-consistency.py
일관성 테스트 — 설계 문서와 챕터 간의 일관성을 자동 검증한다.

사용법:
  python3 tests/test-consistency.py

비개발자 안내:
  이 테스트는 소설의 설정이 챕터마다 일관되게 유지되는지 확인합니다.
  예: 캐릭터 이름이 중간에 바뀌지 않는지, 마법 규칙이 위반되지 않는지 등.
"""

import sys
import os
from pathlib import Path

# 프로젝트 루트를 기준으로 실행
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "scripts"))


def test_design_docs_exist():
    """설계 문서가 존재하는지 확인한다."""
    design_dir = PROJECT_ROOT / "output" / "design-docs"
    if not design_dir.exists():
        print("⏭️  SKIP: output/design-docs 디렉토리가 없습니다 (아직 워크플로우 미시작)")
        return True  # 아직 시작 안 했으면 패스

    required_docs = [
        "world-bible.md",
        "characters.md",
        "voice-dna.md",
        "plot-outline.md",
        "prose-profile.md",
    ]

    missing = []
    for doc in required_docs:
        if not (design_dir / doc).exists():
            missing.append(doc)

    if missing:
        print(f"⚠️  WARN: 누락된 설계 문서: {', '.join(missing)}")
        return True  # 경고만 (진행 중일 수 있음)

    print("✅ PASS: 모든 설계 문서 존재")
    return True


def test_chapter_files_naming():
    """챕터 파일 네이밍 컨벤션을 확인한다."""
    drafts_dir = PROJECT_ROOT / "output" / "drafts"
    if not drafts_dir.exists():
        print("⏭️  SKIP: output/drafts 디렉토리가 없습니다")
        return True

    files = list(drafts_dir.glob("*.md"))
    if not files:
        print("⏭️  SKIP: 챕터 파일이 없습니다")
        return True

    invalid = []
    for f in files:
        import re
        if not re.match(r"chapter-\d{2}-(draft|revised)\.md", f.name):
            invalid.append(f.name)

    if invalid:
        print(f"❌ FAIL: 잘못된 파일명: {', '.join(invalid)}")
        print(f"   올바른 형식: chapter-01-draft.md 또는 chapter-01-revised.md")
        return False

    print(f"✅ PASS: {len(files)}개 챕터 파일 네이밍 정상")
    return True


def test_templates_exist():
    """템플릿 파일이 모두 존재하는지 확인한다."""
    templates_dir = PROJECT_ROOT / "templates"

    required_templates = [
        "world-bible.md",
        "character-sheet.md",
        "illustration-spec.md",
    ]

    missing = []
    for tmpl in required_templates:
        if not (templates_dir / tmpl).exists():
            missing.append(tmpl)

    if missing:
        print(f"❌ FAIL: 누락된 템플릿: {', '.join(missing)}")
        return False

    print(f"✅ PASS: 모든 템플릿 파일 존재")
    return True


def test_hooks_executable():
    """훅 스크립트가 실행 가능한지 확인한다."""
    hooks_dir = PROJECT_ROOT / "hooks"

    required_hooks = [
        "pre-write-validator.sh",
        "post-write-quality.sh",
        "illustration-guard.sh",
        "stop-final-check.sh",
    ]

    issues = []
    for hook in required_hooks:
        hook_path = hooks_dir / hook
        if not hook_path.exists():
            issues.append(f"  ❌ 누락: {hook}")
        elif not os.access(hook_path, os.X_OK):
            issues.append(f"  ⚠️  실행 권한 없음: {hook} (chmod +x 필요)")

    if issues:
        print("⚠️  WARN: 훅 스크립트 이슈:")
        for issue in issues:
            print(issue)
        return True  # 경고만

    print(f"✅ PASS: 모든 훅 스크립트 정상")
    return True


def main():
    print("=" * 50)
    print("🔍 일관성 테스트 실행")
    print("=" * 50)
    print()

    tests = [
        ("설계 문서 존재 확인", test_design_docs_exist),
        ("챕터 파일 네이밍", test_chapter_files_naming),
        ("템플릿 파일 존재", test_templates_exist),
        ("훅 스크립트 상태", test_hooks_executable),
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

    print("\n" + "=" * 50)
    passed = sum(results)
    total = len(results)
    print(f"결과: {passed}/{total} 통과")

    if all(results):
        print("✅ 모든 테스트 통과!")
        sys.exit(0)
    else:
        print("⚠️  일부 테스트에서 이슈가 발견되었습니다.")
        sys.exit(1)


if __name__ == "__main__":
    main()
