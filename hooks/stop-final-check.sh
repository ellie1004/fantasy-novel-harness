#!/bin/bash
# hooks/stop-final-check.sh
# Stop Hook: 에이전트 작업 종료 시 최종 완성도 검증
#
# 최종 빌드(Step 10) 단계에서 모든 산출물이 갖춰졌는지 확인한다.

set -euo pipefail

echo "🏁 [Final Check] 최종 완성도 검증 시작..." >&2

WARNINGS=()

# 1. 설계 문서 완전성 체크
DESIGN_DOCS=(
  "output/design-docs/world-bible.md"
  "output/design-docs/characters.md"
  "output/design-docs/voice-dna.md"
  "output/design-docs/plot-outline.md"
  "output/design-docs/prose-profile.md"
)

for doc in "${DESIGN_DOCS[@]}"; do
  if [[ ! -f "$doc" ]]; then
    WARNINGS+=("📄 설계 문서 누락: $doc")
  fi
done

# 2. 챕터 초안 존재 확인
DRAFT_COUNT=$(find output/drafts/ -name "chapter-*-draft.md" 2>/dev/null | wc -l || echo 0)
REVISED_COUNT=$(find output/drafts/ -name "chapter-*-revised.md" 2>/dev/null | wc -l || echo 0)

if [[ $DRAFT_COUNT -eq 0 ]]; then
  WARNINGS+=("📝 챕터 초안이 하나도 없습니다.")
elif [[ $REVISED_COUNT -lt $DRAFT_COUNT ]]; then
  WARNINGS+=("📝 리라이팅이 완료되지 않은 챕터가 있습니다 (초안: ${DRAFT_COUNT}개, 수정본: ${REVISED_COUNT}개)")
fi

# 3. 삽화 존재 확인
ILLUST_COUNT=$(find output/illustrations/ -type f \( -name "*.svg" -o -name "*.png" -o -name "*.jpg" \) 2>/dev/null | wc -l || echo 0)

if [[ $ILLUST_COUNT -eq 0 ]]; then
  WARNINGS+=("🎨 삽화가 하나도 생성되지 않았습니다.")
elif [[ $DRAFT_COUNT -gt 0 ]] && [[ $ILLUST_COUNT -lt $((DRAFT_COUNT / 2)) ]]; then
  WARNINGS+=("🎨 삽화 수(${ILLUST_COUNT}개)가 챕터 수(${DRAFT_COUNT}개) 대비 적습니다.")
fi

# 4. 최종 결과물 존재 확인
FINAL_COUNT=$(find output/final/ -type f 2>/dev/null | wc -l || echo 0)
if [[ $FINAL_COUNT -eq 0 ]]; then
  WARNINGS+=("📦 최종 결과물(output/final/)이 아직 생성되지 않았습니다.")
fi

# 결과 출력
if [[ ${#WARNINGS[@]} -gt 0 ]]; then
  echo "" >&2
  echo "⚠️  [Final Check] 완성도 경고:" >&2
  for warn in "${WARNINGS[@]}"; do
    echo "   $warn" >&2
  done
  echo "" >&2
  echo "모든 항목이 완료되었는지 확인하세요." >&2
else
  echo "✅ [Final Check] 모든 산출물이 확인되었습니다. 소설 완성!" >&2
fi

exit 0
