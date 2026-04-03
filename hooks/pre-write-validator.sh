#!/bin/bash
# hooks/pre-write-validator.sh
# PreToolUse Hook: 파일 수정 전 세계관·캐릭터·마법 체계 일관성 검증
# 
# 이 훅은 에이전트가 Write/Edit 도구를 사용하기 전에 자동 실행된다.
# 일관성 위반이 발견되면 exit 2로 수정을 차단한다.

set -euo pipefail

# stdin에서 JSON 입력 읽기
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# 챕터 파일이 아니면 패스
if [[ ! "$FILE_PATH" =~ output/drafts/chapter.*\.md$ ]]; then
  exit 0
fi

echo "🔍 [Pre-Write Validator] 일관성 검증 시작: $FILE_PATH" >&2

# 설계 문서 존재 확인
DESIGN_DIR="output/design-docs"
ERRORS=()

# 1. 세계관 바이블 존재 확인
if [[ ! -f "$DESIGN_DIR/world-bible.md" ]]; then
  ERRORS+=("⚠️  세계관 바이블(world-bible.md)이 아직 생성되지 않았습니다. Step 1을 먼저 완료하세요.")
fi

# 2. 캐릭터 시트 존재 확인
if [[ ! -f "$DESIGN_DIR/characters.md" ]]; then
  ERRORS+=("⚠️  캐릭터 시트(characters.md)가 아직 생성되지 않았습니다. Step 3을 먼저 완료하세요.")
fi

# 3. 음성 DNA 존재 확인
if [[ ! -f "$DESIGN_DIR/voice-dna.md" ]]; then
  ERRORS+=("⚠️  음성 DNA(voice-dna.md)가 아직 생성되지 않았습니다. Step 3B를 먼저 완료하세요.")
fi

# 4. 플롯 아웃라인 존재 확인
if [[ ! -f "$DESIGN_DIR/plot-outline.md" ]]; then
  ERRORS+=("⚠️  플롯 아웃라인(plot-outline.md)이 아직 생성되지 않았습니다. Step 4를 먼저 완료하세요.")
fi

# 5. 문체 프로필 존재 확인
if [[ ! -f "$DESIGN_DIR/prose-profile.md" ]]; then
  ERRORS+=("⚠️  문체 프로필(prose-profile.md)이 아직 생성되지 않았습니다. Step 5를 먼저 완료하세요.")
fi

# 에러가 있으면 차단
if [[ ${#ERRORS[@]} -gt 0 ]]; then
  echo "❌ [Pre-Write Validator] 집필 전 필수 설계 문서가 누락되었습니다:" >&2
  for err in "${ERRORS[@]}"; do
    echo "   $err" >&2
  done
  echo "" >&2
  echo "챕터 집필(Step 6)은 모든 설계 문서(Step 1~5)가 완료된 후에 진행할 수 있습니다." >&2
  exit 2
fi

# 6. 내용 기반 일관성 검증 (Python 스크립트 호출)
if [[ -f "scripts/consistency-checker.py" ]]; then
  CONTENT=$(echo "$INPUT" | jq -r '.tool_input.content // empty')
  if [[ -n "$CONTENT" ]]; then
    RESULT=$(echo "$CONTENT" | python3 scripts/consistency-checker.py --mode pre-check 2>&1) || true
    if echo "$RESULT" | grep -q "VIOLATION"; then
      echo "❌ [Pre-Write Validator] 일관성 위반 발견:" >&2
      echo "$RESULT" >&2
      exit 2
    fi
  fi
fi

echo "✅ [Pre-Write Validator] 일관성 검증 통과" >&2
exit 0
