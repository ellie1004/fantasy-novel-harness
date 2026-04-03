#!/usr/bin/env python3
"""
scripts/generate-illustration.py
삽화 생성 스크립트 — 삽화 스펙을 기반으로 SVG/HTML 일러스트레이션을 생성한다.

사용법:
  python3 scripts/generate-illustration.py --spec output/design-docs/illustration-specs.md --scene ch01-s01
  python3 scripts/generate-illustration.py --spec output/design-docs/illustration-specs.md --all

산출물:
  output/illustrations/chapter-XX-scene-XX.svg (또는 .png)

비개발자 안내:
  이 스크립트는 텍스트로 작성된 삽화 설명서(illustration-specs.md)를 읽어서
  실제 이미지 파일로 변환하는 프로그램입니다.
  AI 에이전트가 Step 6.5에서 자동으로 호출합니다.
"""

import sys
import os
import re
import json
import argparse
from pathlib import Path


def parse_illustration_specs(spec_path):
    """삽화 스펙 문서를 파싱하여 각 삽화의 정보를 추출한다."""
    content = Path(spec_path).read_text(encoding="utf-8")
    illustrations = []

    # "### 삽화 #N:" 패턴으로 분리
    sections = re.split(r"### 삽화 #\d+:", content)

    for section in sections[1:]:  # 첫 번째는 헤더이므로 건너뜀
        illust = {}

        # 장면 ID
        id_match = re.search(r"\*\*장면 ID\*\*\s*\|\s*(.+?)(?:\s*\||\n)", section)
        if id_match:
            illust["scene_id"] = id_match.group(1).strip()

        # 제목
        title_match = re.search(r"^(.+?)$", section.strip(), re.MULTILINE)
        if title_match:
            illust["title"] = title_match.group(1).strip()

        # 감정 톤
        emotion_match = re.search(r"\*\*주요 감정\*\*:\s*(.+?)(?:\n|$)", section)
        if emotion_match:
            illust["emotion"] = emotion_match.group(1).strip()

        # 색감 팔레트
        colors = re.findall(r"#([0-9A-Fa-f]{6})", section)
        illust["colors"] = [f"#{c}" for c in colors] if colors else ["#2C3E50", "#3498DB", "#E74C3C"]

        # 핵심 액션
        action_match = re.search(r"핵심 액션\n>?\s*(.+?)(?:\n\n|$)", section, re.DOTALL)
        if action_match:
            illust["action"] = action_match.group(1).strip()

        if "scene_id" in illust:
            illustrations.append(illust)

    return illustrations


def generate_svg_illustration(illust, output_dir):
    """삽화 스펙을 기반으로 SVG 일러스트레이션을 생성한다.

    이 함수는 기본 SVG 템플릿을 사용하여 양식화된 일러스트를 생성한다.
    실제 프로덕션에서는 AI 이미지 생성 API로 교체할 수 있다.
    """
    scene_id = illust.get("scene_id", "unknown")
    title = illust.get("title", "Untitled Scene")
    emotion = illust.get("emotion", "중립")
    colors = illust.get("colors", ["#2C3E50", "#3498DB", "#E74C3C"])
    action = illust.get("action", "")

    # 색상 할당
    bg_color = colors[0] if len(colors) > 0 else "#2C3E50"
    accent1 = colors[1] if len(colors) > 1 else "#3498DB"
    accent2 = colors[2] if len(colors) > 2 else "#E74C3C"

    # 감정에 따른 배경 그래디언트 조정
    emotion_gradients = {
        "경이": ("0%", "#1a1a2e", "#16213e", "#0f3460"),
        "두려움": ("0%", "#1a1a1a", "#2d2d2d", "#4a0000"),
        "결의": ("0%", "#1a1a2e", "#0f3460", "#e94560"),
        "슬픔": ("0%", "#1a1a2e", "#2a2a4a", "#3a3a6a"),
        "기쁨": ("0%", "#fff3e0", "#ffe0b2", "#ffcc80"),
        "분노": ("0%", "#3e0000", "#6e0000", "#b71c1c"),
    }

    grad = emotion_gradients.get(emotion, ("0%", bg_color, accent1, accent2))

    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080">
  <defs>
    <!-- 배경 그래디언트 -->
    <linearGradient id="bg-gradient" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" style="stop-color:{grad[1]};stop-opacity:1" />
      <stop offset="50%" style="stop-color:{grad[2]};stop-opacity:1" />
      <stop offset="100%" style="stop-color:{grad[3]};stop-opacity:1" />
    </linearGradient>

    <!-- 빛 효과 -->
    <radialGradient id="light-glow" cx="50%" cy="40%" r="50%">
      <stop offset="0%" style="stop-color:{accent1};stop-opacity:0.3" />
      <stop offset="100%" style="stop-color:{accent1};stop-opacity:0" />
    </radialGradient>

    <!-- 마법 파티클 효과 -->
    <filter id="glow">
      <feGaussianBlur stdDeviation="3" result="coloredBlur"/>
      <feMerge>
        <feMergeNode in="coloredBlur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>

    <!-- 텍스트 그림자 -->
    <filter id="text-shadow" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="2" stdDeviation="4" flood-color="#000" flood-opacity="0.5"/>
    </filter>
  </defs>

  <!-- 배경 -->
  <rect width="1920" height="1080" fill="url(#bg-gradient)" />

  <!-- 빛 효과 -->
  <ellipse cx="960" cy="400" rx="600" ry="400" fill="url(#light-glow)" />

  <!-- 장식적 프레임 -->
  <rect x="40" y="40" width="1840" height="1000" rx="8" ry="8"
        fill="none" stroke="{accent1}" stroke-width="1" opacity="0.3" />
  <rect x="60" y="60" width="1800" height="960" rx="4" ry="4"
        fill="none" stroke="{accent2}" stroke-width="0.5" opacity="0.2" />

  <!-- 마법 파티클 (장식) -->
  <g filter="url(#glow)" opacity="0.6">
    <circle cx="300" cy="200" r="3" fill="{accent1}" />
    <circle cx="500" cy="150" r="2" fill="{accent2}" />
    <circle cx="700" cy="300" r="4" fill="{accent1}" />
    <circle cx="1200" cy="180" r="3" fill="{accent2}" />
    <circle cx="1400" cy="250" r="2" fill="{accent1}" />
    <circle cx="1600" cy="200" r="3" fill="{accent2}" />
    <circle cx="400" cy="800" r="2" fill="{accent1}" />
    <circle cx="800" cy="850" r="3" fill="{accent2}" />
    <circle cx="1100" cy="750" r="2" fill="{accent1}" />
    <circle cx="1500" cy="820" r="4" fill="{accent2}" />
  </g>

  <!-- 중앙 구도 가이드 (실루엣 자리) -->
  <ellipse cx="960" cy="540" rx="200" ry="300"
           fill="{bg_color}" opacity="0.3" />

  <!-- 장면 제목 -->
  <text x="960" y="980" text-anchor="middle"
        font-family="Georgia, serif" font-size="24" fill="white"
        opacity="0.7" filter="url(#text-shadow)">
    {title}
  </text>

  <!-- 장면 ID (작은 텍스트) -->
  <text x="1860" y="1020" text-anchor="end"
        font-family="monospace" font-size="12" fill="white" opacity="0.3">
    {scene_id}
  </text>

  <!-- 감정 라벨 -->
  <text x="80" y="1020"
        font-family="Georgia, serif" font-size="14" fill="{accent1}" opacity="0.5">
    mood: {emotion}
  </text>
</svg>"""

    # SVG 파일 저장
    output_path = Path(output_dir) / f"{scene_id}.svg"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(svg, encoding="utf-8")

    print(f"  🎨 삽화 생성 완료: {output_path}", file=sys.stderr)
    return str(output_path)


def main():
    parser = argparse.ArgumentParser(description="삽화 생성 스크립트")
    parser.add_argument("--spec", required=True, help="삽화 스펙 파일 경로")
    parser.add_argument("--scene", help="특정 장면 ID만 생성")
    parser.add_argument("--all", action="store_true", help="모든 장면 생성")
    parser.add_argument("--output-dir", default="output/illustrations", help="출력 디렉토리")
    args = parser.parse_args()

    if not Path(args.spec).exists():
        print(f"❌ 삽화 스펙 파일을 찾을 수 없습니다: {args.spec}", file=sys.stderr)
        sys.exit(1)

    illustrations = parse_illustration_specs(args.spec)

    if not illustrations:
        print("⚠️  삽화 스펙에서 삽화 정보를 추출하지 못했습니다.", file=sys.stderr)
        sys.exit(1)

    print(f"📋 총 {len(illustrations)}개 삽화 스펙 발견", file=sys.stderr)

    generated = []
    for illust in illustrations:
        if args.scene and illust.get("scene_id") != args.scene:
            continue
        path = generate_svg_illustration(illust, args.output_dir)
        generated.append(path)

    print(f"\n✅ {len(generated)}개 삽화 생성 완료", file=sys.stderr)
    for path in generated:
        print(path)


if __name__ == "__main__":
    main()
