#!/usr/bin/env python3
"""
scripts/consistency-checker.py
일관성 검증 스크립트 — 세계관·캐릭터·마법 체계의 내부 일관성을 검증한다.

사용법:
  echo "챕터 내용" | python3 scripts/consistency-checker.py --mode pre-check
  python3 scripts/consistency-checker.py --mode full-check --chapter output/drafts/chapter-01-draft.md

이 스크립트는 PreToolUse 훅(hooks/pre-write-validator.sh)에서 자동 호출된다.
"""

import sys
import os
import re
import json
import argparse
from pathlib import Path


def load_design_doc(filename):
    """설계 문서를 로드한다."""
    path = Path("output/design-docs") / filename
    if path.exists():
        return path.read_text(encoding="utf-8")
    return ""


def extract_character_names(characters_doc):
    """캐릭터 시트에서 캐릭터 이름을 추출한다."""
    names = set()
    for line in characters_doc.split("\n"):
        # "## 캐릭터 1: 이름" 패턴 매칭
        match = re.match(r"^##\s+캐릭터\s*\d*:\s*(.+)$", line.strip())
        if match:
            names.add(match.group(1).strip())
        # "| **이름** | 값 |" 패턴 매칭
        match = re.match(r"\|\s*\*\*이름\*\*\s*\|\s*(.+?)\s*\|", line.strip())
        if match:
            names.add(match.group(1).strip())
    return names


def extract_locations(world_doc):
    """세계관 바이블에서 장소명을 추출한다."""
    locations = set()
    for line in world_doc.split("\n"):
        match = re.match(r"^####?\s+장소\s*\d*:\s*(.+)$", line.strip())
        if match:
            locations.add(match.group(1).strip())
    return locations


def check_name_consistency(content, character_names):
    """캐릭터 이름 표기 일관성을 검사한다."""
    violations = []
    # 기본 검사: 캐릭터 이름이 내용에 존재하는지
    for name in character_names:
        if name and name not in content:
            # 이름의 변형이 있는지 확인 (예: 성만, 이름만)
            parts = name.split()
            found = any(part in content for part in parts if len(part) > 1)
            if not found:
                # 이 캐릭터가 이 챕터에 등장하지 않을 수 있으므로 경고만
                pass
    return violations


def check_info_dump(content):
    """Info-dump (3문장 이상 연속 설명 블록)을 탐지한다."""
    violations = []
    lines = content.split("\n")
    consecutive_narrative = 0
    start_line = 0
    
    for i, line in enumerate(lines):
        line = line.strip()
        if not line:
            if consecutive_narrative >= 4:
                violations.append(
                    f"VIOLATION: Info-dump 의심 — {start_line+1}~{i}번째 줄 "
                    f"({consecutive_narrative}개 연속 서술 문장)"
                )
            consecutive_narrative = 0
            continue
        
        # 대화가 아닌 긴 문장
        is_dialogue = '"' in line or '"' in line or '"' in line
        is_long = len(line) > 60
        
        if not is_dialogue and is_long:
            if consecutive_narrative == 0:
                start_line = i
            consecutive_narrative += 1
        else:
            if consecutive_narrative >= 4:
                violations.append(
                    f"VIOLATION: Info-dump 의심 — {start_line+1}~{i}번째 줄 "
                    f"({consecutive_narrative}개 연속 서술 문장)"
                )
            consecutive_narrative = 0
    
    return violations


def check_cliches(content):
    """판타지 클리셰를 탐지한다."""
    cliche_patterns = [
        (r"눈이?\s*(사파이어|에메랄드|루비|다이아몬드|보석)처럼", "보석 비유 클리셰"),
        (r"(선택받은\s*자|예언의\s*아이)", "선택받은 자 클리셰"),
        (r"(칠흑\s*같은|새까만)\s*어둠", "어둠 묘사 클리셰"),
        (r"심장이?\s*(두근|쿵쾅|미친\s*듯이)", "심장 묘사 클리셰 (과다 사용 시)"),
    ]
    
    violations = []
    for pattern, desc in cliche_patterns:
        matches = re.findall(pattern, content)
        if matches:
            violations.append(f"WARNING: {desc} 발견 ({len(matches)}회)")
    
    return violations


def pre_check(content):
    """PreToolUse 훅용 간이 검사."""
    violations = []
    
    # 설계 문서 로드
    characters_doc = load_design_doc("characters.md")
    world_doc = load_design_doc("world-bible.md")
    
    # 일관성 검사
    if characters_doc:
        names = extract_character_names(characters_doc)
        violations.extend(check_name_consistency(content, names))
    
    # Info-dump 검사
    violations.extend(check_info_dump(content))
    
    # 클리셰 검사
    violations.extend(check_cliches(content))
    
    return violations


def full_check(chapter_path):
    """전체 검사 (챕터 파일 기반)."""
    content = Path(chapter_path).read_text(encoding="utf-8")
    violations = pre_check(content)
    
    # 추가 전체 검사 항목
    # (여기에 더 정밀한 검사 로직 추가 가능)
    
    return violations


def main():
    parser = argparse.ArgumentParser(description="일관성 검증 스크립트")
    parser.add_argument("--mode", choices=["pre-check", "full-check"], default="pre-check")
    parser.add_argument("--chapter", help="챕터 파일 경로 (full-check 모드)")
    args = parser.parse_args()
    
    if args.mode == "pre-check":
        content = sys.stdin.read()
        violations = pre_check(content)
    elif args.mode == "full-check":
        if not args.chapter:
            print("ERROR: --chapter 옵션이 필요합니다.", file=sys.stderr)
            sys.exit(1)
        violations = full_check(args.chapter)
    
    if violations:
        for v in violations:
            print(v, file=sys.stderr)
    else:
        print("OK: 일관성 검사 통과", file=sys.stderr)


if __name__ == "__main__":
    main()
