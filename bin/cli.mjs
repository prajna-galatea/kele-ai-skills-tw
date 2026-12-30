#!/usr/bin/env node
import { spawn } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';
import process from 'node:process';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2).filter((arg) => arg !== '--');
const help = args.includes('--help') || args.includes('-h');
const showVersion = args.includes('--version') || args.includes('-v');
const minimal = args.includes('--minimal');
const command = args.find((arg) => !arg.startsWith('-')) ?? 'install';

export const REPO = 'prajna-galatea/kele-ai-skills-tw';
const agents = ['-a', 'cursor', 'claude-code', 'antigravity'];

export const coreSkills = ['kele', 'dune-init'];
export const bundledSkills = [
  'grill-with-docs',
  'improve-codebase-architecture',
  'poteto-mode',
  'architect',
  'interrogate',
  'create-verification-skill',
  'maintain-verification-skill',
  'tdd',
];

function skillFlags(names) {
  return names.flatMap((name) => ['--skill', name]);
}

function runSkills(skillsArgs) {
  if (skillsArgs[0] === 'add') {
    console.log('若下方出現 skills.sh 的 Snyk 權限提示，屬技能含本機腳本的標準提醒，不會中斷安裝，全部原始碼公開。這不是安裝失敗，也不用先處理，等它跑完即可。');
  }
  const useShell = process.platform === 'win32';
  const commandArgs = ['--yes', 'skills', ...skillsArgs];
  return new Promise((resolvePromise, reject) => {
    const child = spawn(useShell ? 'npx.cmd' : 'npx', commandArgs, {
      stdio: 'inherit',
      shell: useShell,
    });
    child.on('error', () => {
      console.error('無法執行 npx，請先安裝 Node.js。');
      reject(new Error('npx'));
    });
    child.on('exit', (code) => resolvePromise(code ?? 1));
  });
}

export function skillRoots(home = homedir(), env = process.env) {
  const claudeBase = env.CLAUDE_CONFIG_DIR?.trim() || join(home, '.claude');
  return [join(home, '.cursor', 'skills'), join(claudeBase, 'skills'), join(home, '.agents', 'skills')];
}

const vendoredSkillDirs = [
  ['.agents', 'skills'],
  ['.cursor', 'skills'],
  ['.claude', 'skills'],
];

export function projectHasVendoredSkills(cwd = process.cwd()) {
  return vendoredSkillDirs.some((dir) =>
    coreSkills.some((name) => existsSync(join(cwd, ...dir, name, 'SKILL.md'))),
  );
}

async function installRepo(global = true) {
  const code = await runSkills([
    'add',
    REPO,
    ...(global ? ['-g'] : []),
    '-y',
    ...agents,
    ...skillFlags([...coreSkills, ...bundledSkills]),
  ]);
  if (code !== 0) process.exit(code);
}

async function installAll() {
  await installRepo(true);
  if (projectHasVendoredSkills()) await installRepo(false);
}

export function packageVersion() {
  const pkgPath = new URL('../package.json', import.meta.url);
  return JSON.parse(readFileSync(pkgPath, 'utf8')).version;
}

export function helpText() {
  return `用法：
  npx kele-ai-tw                  安裝本倉庫全部技能（正體中文台灣版）
  npx kele-ai-tw --minimal        只安裝 kele 和 dune-init
  npx kele-ai-tw update           更新已安裝的技能；目前目錄已有副本時一併蓋掉
  npx kele-ai-tw --version        查看版本號

預設會裝這 10 支（全部是正體中文台灣版內容，或上游英文原文）：
  kele、dune-init
  grill-with-docs、improve-codebase-architecture
  poteto-mode、architect、interrogate、create-verification-skill、maintain-verification-skill、tdd

會裝到 Cursor、Claude Code 和 Antigravity。Antigravity 的全域技能在 ~/.gemini/config/skills/。目前目錄已有 kele 或 dune-init 副本時，安裝與 update 會用本倉庫最新版蓋掉。

這 10 支都關掉了自動觸發：kele 只在輸入 /kele 時執行，dune-init 只在點名時執行；其餘 8 支同樣要點名才動。不輸入 /kele 不會開始這套流程。

來源：原版為 kuidream/kele-ai-skills，本倉庫是正體中文台灣版。`;
}

export function completionMessage(kind) {
  const title = kind === 'update' ? '更新完成。' : '安裝完成。';
  return `${title}輸入 /kele 才會執行。小改動直接改。Plan 模式只出改造計畫。`;
}

async function main() {
  if (help) {
    console.log(helpText());
    return;
  }
  if (showVersion) {
    console.log(packageVersion());
    return;
  }
  if (command === 'update') {
    await installAll();
    const code = await runSkills(['update', '-g', '-y']);
    if (code !== 0) process.exit(code);
    console.log(completionMessage('update'));
    return;
  }
  if (command !== 'install') {
    console.log(helpText());
    process.exit(1);
  }
  if (minimal) await installRepo(true);
  else await installAll();
  console.log(completionMessage('install'));
}

if (process.argv[1] && fileURLToPath(import.meta.url) === process.argv[1]) {
  main().catch(() => process.exit(1));
}
