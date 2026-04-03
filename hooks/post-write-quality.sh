#!/bin/bash
# hooks/post-write-quality.sh
# PostToolUse Hook: 챕터 파일 수정 후 산문 품질 자동 측정
#
# 이 훅은 Write/Edit 도구 실행이 성공한 직후 자동 실행된다.
# 품질 경고는 에이전트에게 피드백으로 전달되지만, 작업을 차단하지는 않는다.

set -euo pipefail

# stdin에서 JSON 입력 읽기
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')

# 챕터 파일이 아니면 패스
if [[ ! "$FILE_PATH" =~ output/drafts/chapter.*\.md$ ]]; then
  exit 0
fi

echo "📊 [Post-Write Quality] 산문 품질 측정 시작: $FILE_PATH" >&2

# 파일이 존재하는지 확인
if [[ ! -f "$FILE_PATH" ]]; then
  echo "⚠️  파일을 찾을 수 없습니다: $FILE_PATH" >&2
  exit 0
fi

CONTENT=$(cat "$FILE_PATH")
WARNINGS=()

# 1. 대화 비율 측정 (간이 측정: 큰따옴표 쌍 기준)
TOTAL_LINES=$(echo "$CONTENT" | wc -l)
DIALOGUE_LINES=$(echo "$CONTENT" | grep -c '"' || true)
if [[ $TOTAL_LINES -gt 0 ]]; then
  DIALOGUE_RATIO=$((DIALOGUE_LINES * 100 / TOTAL_LINES))
  if [[ $DIALOGUE_RATIO -lt 15 ]]; then
    WARNINGS+=("💬 대화 비율이 ${DIALOGUE_RATIO}%로 매우 낮습니다 (권장: 25~55%)")
  elif [[ $DIALOGUE_RATIO -gt 65 ]]; then
    WARNINGS+=("💬 대화 비율이 ${DIALOGUE_RATIO}%로 매우 높습니다 (권장: 25~55%)")
  fi
fi

# 2. 약한 동사 빈도 측정 (한국어 기준)
WEAK_VERBS=$(echo "$CONTENT" | grep -oE '이다\.|있다\.|하다\.|였다\.|있었다\.' | wc -l || true)
TOTAL_SENTENCES=$(echo "$CONTENT" | grep -oE '\.' | wc -l || true)
if [[ $TOTAL_SENTENCES -gt 0 ]]; then
  WEAK_RATIO=$((WEAK_VERBS * 100 / TOTAL_SENTENCES))
  if [[ $WEAK_RATIO -gt 40 ]]; then
    WARNINGS+=("🔤 약한 동사(이다/있다/하다) 비율이 ${WEAK_RATIO}%입니다. 구체적 동사로 교체를 권장합니다.")
  fi
fi

# 3. 동일 어미 연속 사용 체크
CONSECUTIVE_SAME=$(echo "$CONTENT" | grep -oE '했다\.' | head -20 | wc -l || true)
if [[ $CONSECUTIVE_SAME -gt 8 ]]; then
  WARNINGS+=("📝 '~했다' 어미가 과도하게 반복됩니다. 다양한 어미를 사용하세요.")
fi

# 4. 감각 묘사 다양성 (간이 키워드 탐지)
HAS_VISUAL=$(echo "$CONTENT" | grep -ciE '빛|색|그림자|어둠|밝|눈에|보이' || true)
HAS_AUDIO=$(echo "$CONTENT" | grep -ciE '소리|울림|속삭|비명|귓가|들리' || true)
HAS_TOUCH=$(echo "$CONTENT" | grep -ciE '차가|따뜻|거칠|부드|저린|촉감' || true)
HAS_SMELL=$(echo "$CONTENT" | grep -ciE '냄새|향|악취|풍기|코끝' || true)
HAS_TASTE=$(echo "$CONTENT" | grep -ciE '맛|쓴|달|짠|입안' || true)

SENSE_COUNT=0
[[ $HAS_VISUAL -gt 0 ]] && SENSE_COUNT=$((SENSE_COUNT + 1))
[[ $HAS_AUDIO -gt 0 ]] && SENSE_COUNT=$((SENSE_COUNT + 1))
[[ $HAS_TOUCH -gt 0 ]] && SENSE_COUNT=$((SENSE_COUNT + 1))
[[ $HAS_SMELL -gt 0 ]] && SENSE_COUNT=$((SENSE_COUNT + 1))
[[ $HAS_TASTE -gt 0 ]] && SENSE_COUNT=$((SENSE_COUNT + 1))

if [[ $SENSE_COUNT -lt 3 ]]; then
  WARNINGS+=("👁️ 감각 묘사가 ${SENSE_COUNT}/5 종류만 감지되었습니다 (권장: 3종 이상). 누락된 감각: $(
    [[ $HAS_VISUAL -eq 0 ]] && echo -n '시각 '
    [[ $HAS_AUDIO -eq 0 ]] && echo -n '청각 '
    [[ $HAS_TOUCH -eq 0 ]] && echo -n '촉각 '
    [[ $HAS_SMELL -eq 0 ]] && echo -n '후각 '
    [[ $HAS_TASTE -eq 0 ]] && echo -n '미각 '
  )")
fi

# 5. Info-dump 의심 구간 탐지 (3문장 이상 연속 설명)
# 대화가 아닌 연속 긴 문장 블록 탐지
LONG_BLOCKS=$(echo "$CONTENT" | awk '
  BEGIN { count=0 }
  /^[^"]*$/ && length > 80 { count++ }
  /^[^"]*$/ && length <= 80 { 
    if (count >= 4) printf "Line %d: %d consecutive long narrative sentences\n", NR-count, count
    count=0 
  }
  /"/ { 
    if (count >= 4) printf "Line %d: %d consecutive long narrative sentences\n", NR-count, count
    count=0 
  }
  END {
    if (count >= 4) printf "Line %d: %d consecutive long narrative sentences\n", NR-count, count
  }
') || true

if [[ -n "$LONG_BLOCKS" ]]; then
  WARNINGS+=("📖 Info-dump 의심 구간이 발견되었습니다. 서술을 대화·행동으로 분산하세요.")
fi

# 결과 출력
if [[ ${#WARNINGS[@]} -gt 0 ]]; then
  echo "" >&2
  echo "⚠️  [Post-Write Quality] 산문 품질 경고:" >&2
  for warn in "${WARNINGS[@]}"; do
    echo "   $warn" >&2
  done
  echo "" >&2
  echo "위 항목은 리라이팅(Step 8)에서 개선할 수 있습니다." >&2
else
  echo "✅ [Post-Write Quality] 기본 산문 품질 검사 통과" >&2
fi

exit 0
