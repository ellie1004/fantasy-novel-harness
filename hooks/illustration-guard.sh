#!/bin/bash
# hooks/illustration-guard.sh
# PreToolUse Hook: 삽화 파일 생성 전 캐릭터·세계관 일관성 검증
#
# 삽화 스펙이 세계관 바이블과 캐릭터 시트에 부합하는지 확인한다.

set -euo pipefail

INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# 삽화 관련 파일이 아니면 패스
if [[ ! "$FILE_PATH" =~ output/illustrations/ ]] && [[ ! "$FILE_PATH" =~ illustration-spec ]]; then
  exit 0
fi

echo "🎨 [Illustration Guard] 삽화 일관성 검증 시작: $FILE_PATH" >&2

ERRORS=()

# 1. 캐릭터 시트 존재 확인
if [[ ! -f "output/design-docs/characters.md" ]]; then
  ERRORS+=("캐릭터 시트가 없으면 삽화의 캐릭터 외모 일관성을 보장할 수 없습니다.")
fi

# 2. 세계관 바이블 존재 확인
if [[ ! -f "output/design-docs/world-bible.md" ]]; then
  ERRORS+=("세계관 바이블이 없으면 삽화의 배경 설정 일관성을 보장할 수 없습니다.")
fi

# 3. 삽화 스펙에 필수 항목 포함 여부 (내용 기반)
CONTENT=$(echo "$INPUT" | jq -r '.tool_input.content // empty')
if [[ -n "$CONTENT" ]] && [[ "$FILE_PATH" =~ illustration-spec ]]; then
  if ! echo "$CONTENT" | grep -qi "등장.*캐릭터\|characters\|캐릭터"; then
    ERRORS+=("삽화 스펙에 등장 캐릭터 정보가 누락되었습니다.")
  fi
  if ! echo "$CONTENT" | grep -qi "배경\|background\|장소\|location"; then
    ERRORS+=("삽화 스펙에 배경/장소 정보가 누락되었습니다.")
  fi
  if ! echo "$CONTENT" | grep -qi "감정.*톤\|mood\|분위기\|emotion"; then
    ERRORS+=("삽화 스펙에 감정 톤/분위기 정보가 누락되었습니다.")
  fi
fi

if [[ ${#ERRORS[@]} -gt 0 ]]; then
  echo "❌ [Illustration Guard] 삽화 일관성 위반:" >&2
  for err in "${ERRORS[@]}"; do
    echo "   ⚠️  $err" >&2
  done
  exit 2
fi

echo "✅ [Illustration Guard] 삽화 검증 통과" >&2
exit 0
