import assert from 'node:assert/strict';
import { existsSync, mkdtempSync, mkdirSync, readdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  bundledSkills,
  coreSkills,
  helpText,
  packageVersion,
  projectHasVendoredSkills,
  REPO,
  skillRoots,
} from '../bin/cli.mjs';

const root = fileURLToPath(new URL('..', import.meta.url));
const allSkills = [...coreSkills, ...bundledSkills];

function frontmatter(file) {
  const text = readFileSync(file, 'utf8');
  assert.ok(text.startsWith('---\n'), `${file} 沒有 frontmatter`);
  const end = text.indexOf('\n---', 3);
  assert.ok(end > 0, `${file} frontmatter 沒有結尾`);
  return text.slice(4, end);
}

test('技能根目錄相容 CLAUDE_CONFIG_DIR 和 .agents', () => {
  const home = join('C:', 'Users', 'me');
  const roots = skillRoots(home, { CLAUDE_CONFIG_DIR: join('D:', 'claude') });
  assert.deepEqual(roots, [
    join(home, '.cursor', 'skills'),
    join('D:', 'claude', 'skills'),
    join(home, '.agents', 'skills'),
  ]);
  const fallback = skillRoots(home, { CLAUDE_CONFIG_DIR: '  ' });
  assert.equal(fallback[1], join(home, '.claude', 'skills'));
});

test('目前目錄已有副本時才再按專案安裝一次', () => {
  const dir = mkdtempSync(join(tmpdir(), 'kele-skills-'));
  try {
    assert.equal(projectHasVendoredSkills(dir), false);
    const skillDir = join(dir, '.agents', 'skills', 'dune-init');
    mkdirSync(skillDir, { recursive: true });
    writeFileSync(join(skillDir, 'SKILL.md'), '---\nname: dune-init\n---\n');
    assert.equal(projectHasVendoredSkills(dir), true);
  } finally {
    rmSync(dir, { recursive: true, force: true });
  }
});

test('說明文字和安裝清單一致', () => {
  const help = helpText();
  assert.match(help, /正體中文台灣版/);
  assert.match(help, /只安裝 kele 和 dune-init|只安裝 kele 和 dune-init/);
  assert.match(help, /會裝到 Cursor、Claude Code 和 Antigravity/);
  assert.match(help, /只在輸入 \/kele 時執行/);
  assert.match(help, /不輸入 \/kele 不會開始這套流程/);
  for (const name of allSkills) assert.ok(help.includes(name), `說明文字漏了 ${name}`);
  assert.ok(REPO.length > 0);
});

test('版本號和 package.json 一致', () => {
  const pkg = JSON.parse(readFileSync(join(root, 'package.json'), 'utf8'));
  assert.equal(packageVersion(), pkg.version);
  assert.equal(pkg.repository, `https://github.com/${REPO}`);
});

test('skills/ 目錄和清單一致，每支都有 SKILL.md', () => {
  const dirs = readdirSync(join(root, 'skills'), { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .sort();
  assert.deepEqual(dirs, [...allSkills].sort());
  for (const name of allSkills) {
    assert.ok(existsSync(join(root, 'skills', name, 'SKILL.md')), `${name} 缺 SKILL.md`);
  }
});

test('每支技能的 name 與目錄相同，而且都關掉自動觸發', () => {
  for (const name of allSkills) {
    const front = frontmatter(join(root, 'skills', name, 'SKILL.md'));
    assert.match(front, new RegExp(`^name:\\s*${name}\\s*$`, 'm'), `${name} 的 name 不對`);
    assert.match(front, /^disable-model-invocation:\s*true\s*$/m, `${name} 沒有關掉自動觸發`);
  }
});

test('grill-with-docs 自帶材料，不再呼叫其他技能，並有兩輪十題上限', () => {
  const dir = join(root, 'skills', 'grill-with-docs');
  const skill = readFileSync(join(dir, 'SKILL.md'), 'utf8');
  for (const ref of ['grilling.md', 'domain-modeling.md', 'ADR-FORMAT.md', 'GLOSSARY-FORMAT.md']) {
    assert.ok(existsSync(join(dir, 'references', ref)), `缺 references/${ref}`);
    assert.ok(skill.includes(ref), `SKILL.md 沒提到 ${ref}`);
  }
  assert.doesNotMatch(skill, /Call the Skill tool/i);
  assert.match(skill, /最多 2 輪/);
  assert.match(skill, /10 個核心問題/);
});

test('kele 內建可選注入的演化搜尋（autoresearch）且不綁定 Lead 代理人', () => {
  const dir = join(root, 'skills', 'kele');
  const skill = readFileSync(join(dir, 'SKILL.md'), 'utf8');
  const refPath = join(dir, 'references', 'autoresearch.md');
  const prog = readFileSync(join(dir, 'references', 'progressive.md'), 'utf8');
  const syncTool = readFileSync(join(root, 'tools', 'sync_upstream.py'), 'utf8');

  assert.ok(existsSync(refPath), '缺 skills/kele/references/autoresearch.md');
  const ref = readFileSync(refPath, 'utf8');

  assert.ok(skill.includes('references/autoresearch.md'), 'SKILL.md 沒引用 references/autoresearch.md');
  assert.ok(skill.includes('docs/autoresearch.md'), 'SKILL.md 沒納入 docs/autoresearch.md');
  assert.ok(skill.includes('在哪一個 AI 工具裡導入就在哪裡當 Lead'), 'SKILL.md 缺少 Lead 無綁定原則');
  assert.ok(prog.includes('docs/autoresearch.md'), 'progressive.md 缺少 docs/autoresearch.md 索引項');

  assert.match(ref, /目前對話就是 Lead/);
  assert.match(ref, /路線 A：Alma/);
  assert.match(ref, /路線 B：原生通用排程/);
  assert.match(ref, /Keep-or-Revert/);
  assert.match(ref, /git worktree/);
  assert.ok(syncTool.includes('skills/kele/references/autoresearch.md'), 'sync_upstream.py 未保護 autoresearch.md');
  assert.ok(skill.includes('合規自動提交 Git'), 'SKILL.md 缺少合規自動提交 Git 規則');
});
