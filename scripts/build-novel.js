#!/usr/bin/env node
/**
 * scripts/build-novel.js
 * 최종 소설 빌드 스크립트 — 챕터와 삽화를 조합하여 완성 소설을 생성한다.
 *
 * 사용법:
 *   node scripts/build-novel.js
 *   node scripts/build-novel.js --title "나의 판타지 소설"
 *   node scripts/build-novel.js --format docx   (docx | md | both)
 *
 * 산출물:
 *   output/final/[소설제목]-final.docx
 *   output/final/[소설제목]-final.md
 *
 * 비개발자 안내:
 *   이 스크립트는 여러 개의 챕터 파일과 삽화 파일을 하나의 소설 파일로
 *   묶어주는 프로그램입니다. Step 10(최종 빌드)에서 자동 호출됩니다.
 */

const fs = require("fs");
const path = require("path");

// ─── 설정 ──────────────────────────────────────────────
const DRAFTS_DIR = "output/drafts";
const ILLUSTRATIONS_DIR = "output/illustrations";
const DESIGN_DOCS_DIR = "output/design-docs";
const FINAL_DIR = "output/final";

// ─── 유틸리티 ───────────────────────────────────────────

function ensureDir(dirPath) {
  if (!fs.existsSync(dirPath)) {
    fs.mkdirSync(dirPath, { recursive: true });
  }
}

function getChapterFiles() {
  if (!fs.existsSync(DRAFTS_DIR)) return [];

  const files = fs.readdirSync(DRAFTS_DIR)
    .filter(f => f.match(/chapter-\d+-(?:revised|draft)\.md$/))
    .sort((a, b) => {
      const numA = parseInt(a.match(/chapter-(\d+)/)?.[1] || "0");
      const numB = parseInt(b.match(/chapter-(\d+)/)?.[1] || "0");
      return numA - numB;
    });

  // 수정본(revised)이 있으면 우선, 없으면 초안(draft) 사용
  const chapterMap = new Map();
  for (const file of files) {
    const num = file.match(/chapter-(\d+)/)?.[1];
    if (!num) continue;

    const isRevised = file.includes("revised");
    if (isRevised || !chapterMap.has(num)) {
      chapterMap.set(num, file);
    }
  }

  return Array.from(chapterMap.entries())
    .sort((a, b) => parseInt(a[0]) - parseInt(b[0]))
    .map(([num, file]) => ({
      number: parseInt(num),
      filename: file,
      filepath: path.join(DRAFTS_DIR, file),
      isRevised: file.includes("revised"),
    }));
}

function getIllustrations() {
  if (!fs.existsSync(ILLUSTRATIONS_DIR)) return [];

  return fs.readdirSync(ILLUSTRATIONS_DIR)
    .filter(f => f.match(/\.(svg|png|jpg|jpeg)$/i))
    .map(f => ({
      filename: f,
      filepath: path.join(ILLUSTRATIONS_DIR, f),
      chapterNum: parseInt(f.match(/chapter-(\d+)/)?.[1] || "0"),
      sceneNum: parseInt(f.match(/scene-(\d+)/)?.[1] || "0"),
    }))
    .sort((a, b) => a.chapterNum - b.chapterNum || a.sceneNum - b.sceneNum);
}

function getNovelTitle() {
  // 명령줄 인자에서 제목 확인
  const titleArg = process.argv.find(a => a.startsWith("--title="));
  if (titleArg) return titleArg.split("=")[1];

  const titleIdx = process.argv.indexOf("--title");
  if (titleIdx !== -1 && process.argv[titleIdx + 1]) {
    return process.argv[titleIdx + 1];
  }

  // 세계관 바이블에서 추출 시도
  const worldBiblePath = path.join(DESIGN_DOCS_DIR, "world-bible.md");
  if (fs.existsSync(worldBiblePath)) {
    const content = fs.readFileSync(worldBiblePath, "utf-8");
    const titleMatch = content.match(/^#\s+(.+)/m);
    if (titleMatch) return titleMatch[1].replace(/[세계관 바이블|World Bible]/g, "").trim();
  }

  return "판타지 소설";
}

// ─── 마크다운 빌드 ──────────────────────────────────────

function buildMarkdown(title, chapters, illustrations) {
  let md = "";

  // 표지
  md += `# ${title}\n\n`;
  md += `---\n\n`;

  // 목차
  md += `## 목차\n\n`;
  for (const ch of chapters) {
    const content = fs.readFileSync(ch.filepath, "utf-8");
    const heading = content.match(/^#\s+(.+)/m)?.[1] || `${ch.number}장`;
    md += `- [${heading}](#chapter-${ch.number})\n`;
  }
  md += `\n---\n\n`;

  // 각 챕터
  for (const ch of chapters) {
    const content = fs.readFileSync(ch.filepath, "utf-8");

    md += `<a id="chapter-${ch.number}"></a>\n\n`;
    md += content;
    md += `\n\n`;

    // 해당 챕터의 삽화 삽입
    const chapterIllusts = illustrations.filter(il => il.chapterNum === ch.number);
    for (const il of chapterIllusts) {
      md += `\n![삽화: ${il.filename}](../illustrations/${il.filename})\n\n`;
    }

    md += `---\n\n`;
  }

  // 에필로그/저작 정보
  md += `\n## 저작 정보\n\n`;
  md += `이 소설은 **Fantasy Novel Harness Engineering System**으로 제작되었습니다.\n\n`;
  md += `- 세계관 설계 → 마법 체계 → 캐릭터 → 플롯 → 문체 → 집필 → 삽화 → 진단 → 리라이팅 → 완성\n`;
  md += `- 하네스 엔지니어링: AI 에이전트의 행동을 기계적 훅으로 제어하는 자동화 시스템\n`;

  return md;
}

// ─── 메인 ───────────────────────────────────────────────

function main() {
  console.log("📖 [Build Novel] 최종 소설 빌드 시작...\n");

  // 디렉토리 확인
  ensureDir(FINAL_DIR);

  // 챕터 수집
  const chapters = getChapterFiles();
  if (chapters.length === 0) {
    console.error("❌ 챕터 파일이 없습니다. Step 6(집필)을 먼저 완료하세요.");
    process.exit(1);
  }

  // 삽화 수집
  const illustrations = getIllustrations();

  // 제목 결정
  const title = getNovelTitle();

  console.log(`📚 소설 제목: ${title}`);
  console.log(`📝 챕터 수: ${chapters.length}개`);
  console.log(`🎨 삽화 수: ${illustrations.length}개`);
  console.log(`   - 수정본 사용: ${chapters.filter(c => c.isRevised).length}개`);
  console.log(`   - 초안 사용: ${chapters.filter(c => !c.isRevised).length}개`);
  console.log("");

  // 마크다운 빌드
  const safeTitle = title.replace(/[^가-힣a-zA-Z0-9\s]/g, "").replace(/\s+/g, "-");
  const mdContent = buildMarkdown(title, chapters, illustrations);
  const mdPath = path.join(FINAL_DIR, `${safeTitle}-final.md`);
  fs.writeFileSync(mdPath, mdContent, "utf-8");
  console.log(`✅ 마크다운 버전 생성: ${mdPath}`);

  // 삽화 복사 (final 디렉토리에)
  if (illustrations.length > 0) {
    const illustDir = path.join(FINAL_DIR, "illustrations");
    ensureDir(illustDir);
    for (const il of illustrations) {
      const destPath = path.join(illustDir, il.filename);
      fs.copyFileSync(il.filepath, destPath);
    }
    console.log(`✅ 삽화 ${illustrations.length}개 복사 완료`);
  }

  // 빌드 요약
  console.log("\n" + "=".repeat(50));
  console.log("📖 소설 빌드 완료!");
  console.log("=".repeat(50));
  console.log(`\n최종 결과물:`);
  console.log(`  📄 ${mdPath}`);
  console.log(`\n.docx 빌드가 필요하면 AI 에이전트에게 요청하세요:`);
  console.log(`  > "최종 마크다운을 .docx로 변환해줘"`);
}

main();
