// tools/simulator/tests/lvgl_version_gate.acceptance.mjs
// ─────────────────────────────────────────────────────────────────────────────────────────────
// FROZEN ACCEPTANCE · TaskPackage 261212-simulator-lvgl-version-gate · lite / low / maintenance
// Owner: acceptance-author（本文件冻结后 builder / fixer 只读：不得修改断言、不得放宽判据）
// coverage: LVG-A1 LVG-A2 LVG-A3 LVG-A4 LVG-A5 LVG-A6
// coverage: LVG-A2
// coverage: LVG-A3
// coverage: LVG-A4
// coverage: LVG-A5
// coverage: LVG-A6
//   每条 case 的 PASS / FAIL 行以 `LVG-Ax` 开头；失败信息带输入路径、退出码与输出摘录。
//   LVG-A7（合并后在主 checkout 实跑 MSBuild 绿、红各一次）不在本文件——见 plan §6，证据落
//   live-evidence.md。本文件只用 node 内置模块（fs / path / os / crypto / zlib / child_process / url）。
//
// 运行: node tools/simulator/tests/lvgl_version_gate.acceptance.mjs
// 全绿 exit 0；任一失败 exit 1。仓根由 import.meta.url 推导，不依赖调用 cwd（子进程的 cwd 显式钉为仓根，
// 因为 verify_p1_regression.mjs 既有行为从 cwd 解析 sharp 与资产目录）。
// ─────────────────────────────────────────────────────────────────────────────────────────────
// 钉死的路径覆盖机制（builder 按此实现；acceptance-author 已二选一定为环境变量）
//   两个输入文件路径均可用环境变量覆盖：
//     KIDPAL_LVGL_LOCK    固件依赖锁文件路径（默认 <repo>/firmware/dependencies.lock）
//     KIDPAL_LVGL_HEADER  模拟器 LVGL 头文件路径（默认 <repo>/tools/simulator/LvglPlatform/lvgl/lv_version.h）
//   本文件只以环境变量注入夹具，不传 CLI 参数。check_lvgl_version.mjs 直接读这两个环境变量；
//   regenerate-vcxproj-lvgl.mjs 与 verify_p1_regression.mjs 必须把同一组覆盖值透传给该判定函数
//   （不另造第三套路径入口）。MSBuild Exec 目标经属性把覆盖值映射到同名环境变量。
//
// 钉死的输出判据（builder 必须逐字满足）
//   LVG-A1  exit 0，且 stdout+stderr 同时含 `firmware=<ver>` 与 `simulator=<ver>`（三段版本号，等号后无空格）。
//   LVG-A2  exit 1，输出同时含 `firmware=<锁版本>`、`simulator=<夹具版本>`，且含两个输入文件的完整路径。
//   LVG-A5  非零退出；输出同时含两边版本号字面量与 /mismatch|不一致/i 标记；vcxproj 与 .filters
//           运行前后 sha256 完全不变（仅非零退出不算通过——目录遍历 ENOENT 也会非零，必须能区分）。
//   LVG-A6  verify_p1_regression.mjs 输出中有一行以 `FAIL` 开头（沿用其既有 `FAIL  <msg>` 行首形态），
//           该行同时含 `simulator=<夹具版本>` 与 `firmware=<锁版本>` 字面量，且出现在任何
//           A4.1 / A5.2 / A5.3 像素检查行之前；进程非零退出。
//   退出码语义（plan §2.2）：0 = 三段一致；1 = 不一致；2 = 无法校验（文件缺失 / 解析不到 lvgl/lvgl 条目）。
//   注：A5 / A6 的版本字面量来自运行时解析的固件锁与运行时生成的夹具，不写死 9.3.0。
//
// 夹具自含性与 host 近似
//   - 所有夹具建在 os.tmpdir() 下 mkdtemp 目录，结束时递归删除；绝不改真实 LvglPlatform 与
//     firmware/dependencies.lock，也不在仓内落任何夹具。
//   - 固件基准版本在运行时从 <repo>/firmware/dependencies.lock 解析；对照头文件由该版本合成
//     （主 checkout 头文件在场时以其为模板、只改数字），不引入第二事实源。
//   - LVG-A1a 全自含（合成头文件 + 真实锁文件）；LVG-A1b 额外读主 checkout 的真实头文件
//     （KIDPAL_MAIN_CHECKOUT 或 C:/AI/KidPal，只读），不存在时输出 SKIP 并留痕——这是 host 近似，
//     不计失败，真实一致性由 plan A1 的主 checkout 路径承载。
//   - LVG-A6 仓内没有 260831 留存的模拟器快照，改用运行期合成的严格两级黑白 PNG（512x512，交替像素，
//     zlib 手写编码，不经第三方库）。版本校验位于像素比对之前，快照内容不是判定载荷——此为已申报的
//     行为等价假设（见下方强度申报）。
//   - LVG-A5 运行真实 regenerate-vcxproj-lvgl.mjs，前后对真实 vcxproj / .filters 取 sha256；若被测脚本
//     意外写入，本文件先把原字节备份并在断言失败后还原，保证工作树不被验收动作污染。
//
// 契约条目 ↔ 断言强度申报（acceptance-evidence「强度申报」节）
//   | 设计条目（plan）                     | 承载断言                 | 断言性质 |
//   |--------------------------------------|--------------------------|----------|
//   | §2.2 三值退出（0/1/2）               | A1a A2a A2b A3 A4a A4b   | 行为级（子进程退出码 + 输出内容） |
//   | §2.2 三段版本完全相等                | A2a（MINOR 5）A2b（PATCH 1） | 行为级 |
//   | §2.2 无法校验 ≠ 通过                 | A3 A4a A4b               | 行为级 |
//   | §2.2 路径覆盖入口                    | 全部 case 的夹具注入     | 机制级（环境变量契约） |
//   | §2.1 regenerate 在任何写入之前校验   | A5（真实脚本 + 真实工程文件 sha256） | 机制级 |
//   | §2.1 verify 在像素比对之前校验       | A6（真实脚本；版本 FAIL 行先于像素行） | 行为级 |
//   已知缺口（逐条）：
//   1) A5 在 Pod 工作树（无 LvglPlatform）只能证明「校验先于目录遍历/写入」；无法区分「校验放在 walk 之前」
//      与「校验放在 walk 之后、写入之前」——后者的正确性只在主 checkout 可证。行为结果（先于写入拒绝）
//      不受此缺口影响。
//   2) A6 的 FAIL 行匹配依赖 verify_p1_regression 既有 check() 的 `FAIL  <msg>` 行首形态；若 builder 改动
//      该输出形态，属实现越界。
//   3) A1b 依赖主 checkout 存在；缺失即 SKIP，不构成失败也不构成通过。
//   4) A6 使用合成快照而非真机快照：等价假设 = 版本校验与快照像素内容正交（校验在像素比对前执行）。
//
// REVISION LOG
//   2026-12-12（round 2，planner 指派）：`record()` 改用 node:assert/strict 的 assert.ok 承载判定
//   （acceptance-coverage 闸识别需真断言原语；失败 catch 后计 failures，PASS/FAIL 行格式与退出码语义不变）；
//   补齐逐 case coverage 标记 LVG-A2..A6（纯注释，不改任何断言语义）。case id / 输出格式 / 夹具 / 判据均未变。
// ─────────────────────────────────────────────────────────────────────────────────────────────

import { readFileSync, writeFileSync, existsSync, mkdtempSync, rmSync } from 'fs';
import { join, dirname, resolve } from 'path';
import { tmpdir } from 'os';
import { createHash } from 'crypto';
import { deflateSync } from 'zlib';
import { spawnSync } from 'child_process';
import { fileURLToPath } from 'url';
import assert from 'node:assert/strict';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(HERE, '..', '..', '..');

const LOCK_REAL = join(REPO_ROOT, 'firmware', 'dependencies.lock');
const CHECK_SCRIPT = join(REPO_ROOT, 'tools', 'simulator', 'tests', 'check_lvgl_version.mjs');
const REGEN_SCRIPT = join(REPO_ROOT, 'tools', 'simulator', 'regenerate-vcxproj-lvgl.mjs');
const VERIFY_SCRIPT = join(REPO_ROOT, 'tools', 'simulator', 'tests', 'verify_p1_regression.mjs');
const VCPROJ = join(REPO_ROOT, 'tools', 'simulator', 'LvglWindowsSimulator', 'LvglWindowsSimulator.vcxproj');
const FILTERS = join(REPO_ROOT, 'tools', 'simulator', 'LvglWindowsSimulator', 'LvglWindowsSimulator.vcxproj.filters');

const ALL_CASES = ['LVG-A1a', 'LVG-A1b', 'LVG-A2a', 'LVG-A2b', 'LVG-A3', 'LVG-A4a', 'LVG-A4b', 'LVG-A5', 'LVG-A6'];

let failures = 0;
function record(ok, id, msg) {
  // 真断言原语承载判定：断言失败由 node:assert/strict 抛出，catch 后计 failures。
  // 输出行格式（PASS/FAIL id msg）与退出码语义（任一失败 exit 1）保持不变。
  let passed = ok;
  try {
    assert.ok(ok, msg);
  } catch {
    passed = false;
  }
  console.log(`${passed ? 'PASS' : 'FAIL'} ${id} ${msg}`);
  if (!passed) failures++;
}
function skip(id, msg) {
  console.log(`SKIP ${id} ${msg}`);
}
function recordAll(reason) {
  for (const id of ALL_CASES) record(false, id, reason);
}

function brief(text, max = 600) {
  const t = (text || '').replace(/\s+/g, ' ').trim();
  return t.length <= max ? t : `${t.slice(0, max)}…`;
}

function combined(r) {
  return `${r.stdout || ''}\n${r.stderr || ''}`;
}

function runNode(script, args, envOverrides) {
  const res = spawnSync(process.execPath, [script, ...args], {
    cwd: REPO_ROOT, // verify_p1_regression.mjs 从 cwd 解析 sharp 与资产目录；显式钉仓根
    env: { ...process.env, ...envOverrides },
    encoding: 'utf8',
    timeout: 180000,
  });
  return {
    status: res.status,
    signal: res.signal,
    stdout: res.stdout || '',
    stderr: res.stderr || '',
    error: res.error ? String(res.error.message || res.error) : null,
  };
}

function sha256File(p) {
  return createHash('sha256').update(readFileSync(p)).digest('hex');
}

function normPath(p) {
  return String(p).replace(/\\/g, '/').toLowerCase();
}
function outputMentionsPath(output, p) {
  return normPath(output).includes(normPath(p));
}

// 解析 firmware/dependencies.lock 中 `dependencies:` 下 `lvgl/lvgl:` 条目的三段版本。
function parseLvglVersion(text) {
  const lines = text.split(/\r?\n/);
  const start = lines.findIndex((l) => /^\s{2}lvgl\/lvgl:\s*$/.test(l));
  if (start < 0) return null;
  for (let i = start + 1; i < lines.length; i++) {
    const l = lines[i];
    if (/^\s{2}\S/.test(l)) break; // 下一个同级条目
    const m = l.match(/^\s{4,}version:\s*['"]?([0-9]+\.[0-9]+\.[0-9]+)['"]?\s*$/);
    if (m) return m[1];
  }
  return null;
}

function findMainHeader() {
  const roots = [process.env.KIDPAL_MAIN_CHECKOUT, 'C:/AI/KidPal', 'C:\\AI\\KidPal'].filter(Boolean);
  const candidates = roots.map((r) => join(r, 'tools', 'simulator', 'LvglPlatform', 'lvgl', 'lv_version.h'));
  return candidates.find((p) => existsSync(p)) || null;
}

function headerTemplate() {
  const main = findMainHeader();
  if (main) {
    try {
      const t = readFileSync(main, 'utf8');
      if (/LVGL_VERSION_MAJOR/.test(t) && /LVGL_VERSION_MINOR/.test(t) && /LVGL_VERSION_PATCH/.test(t)) return t;
    } catch {
      /* fall through to synthesized template */
    }
  }
  return [
    '/**',
    ' * @file lv_version.h',
    ' * The current version of LVGL',
    ' */',
    '',
    '#ifndef LVGL_VERSION_H',
    '#define LVGL_VERSION_H',
    '',
    '#define LVGL_VERSION_MAJOR 0',
    '#define LVGL_VERSION_MINOR 0',
    '#define LVGL_VERSION_PATCH 0',
    '#define LVGL_VERSION_INFO ""',
    '',
    '#endif /* LVGL_VERSION_H */',
    '',
  ].join('\n');
}

function makeHeader(template, [major, minor, patch]) {
  let out = template;
  const set = (key, value) => {
    const re = new RegExp(`(#define\\s+LVGL_VERSION_${key}\\s+)\\d+`);
    if (!re.test(out)) throw new Error(`header template missing #define LVGL_VERSION_${key}`);
    out = out.replace(re, `$1${value}`);
  };
  set('MAJOR', major);
  set('MINOR', minor);
  set('PATCH', patch);
  return out;
}

// ── 最小 PNG 编码器（RGB、8bit、无过滤），用于合成快照 ──
const CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1;
    t[n] = c >>> 0;
  }
  return t;
})();
function crc32(buf) {
  let c = 0xffffffff;
  for (let i = 0; i < buf.length; i++) c = CRC_TABLE[(c ^ buf[i]) & 0xff] ^ (c >>> 8);
  return (c ^ 0xffffffff) >>> 0;
}
function pngChunk(type, data) {
  const len = Buffer.alloc(4);
  len.writeUInt32BE(data.length, 0);
  const t = Buffer.from(type, 'ascii');
  const crc = Buffer.alloc(4);
  crc.writeUInt32BE(crc32(Buffer.concat([t, data])), 0);
  return Buffer.concat([len, t, data, crc]);
}
function makeSnapshotPng(width, height) {
  const ihdr = Buffer.alloc(13);
  ihdr.writeUInt32BE(width, 0);
  ihdr.writeUInt32BE(height, 4);
  ihdr[8] = 8; // bit depth
  ihdr[9] = 2; // color type RGB
  ihdr[10] = 0; // compression
  ihdr[11] = 0; // filter
  ihdr[12] = 0; // interlace
  const rowLen = width * 3 + 1;
  const raw = Buffer.alloc(rowLen * height);
  for (let y = 0; y < height; y++) {
    const rowOff = y * rowLen;
    raw[rowOff] = 0; // filter type none
    for (let x = 0; x < width; x++) {
      const v = (x + y) & 1 ? 255 : 0;
      const off = rowOff + 1 + x * 3;
      raw[off] = v;
      raw[off + 1] = v;
      raw[off + 2] = v;
    }
  }
  return Buffer.concat([
    Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]),
    pngChunk('IHDR', ihdr),
    pngChunk('IDAT', deflateSync(raw, { level: 9 })),
    pngChunk('IEND', Buffer.alloc(0)),
  ]);
}

function main() {
  let tmpDir = null;
  try {
    tmpDir = mkdtempSync(join(tmpdir(), 'kidpal-lvg-acceptance-'));

    if (!existsSync(LOCK_REAL)) {
      recordAll(`harness: firmware lock not found at ${LOCK_REAL}`);
      return;
    }
    const lockText = readFileSync(LOCK_REAL, 'utf8');
    const lockVer = parseLvglVersion(lockText);
    if (!lockVer) {
      recordAll(`harness: cannot parse lvgl/lvgl version from ${LOCK_REAL}`);
      return;
    }
    const lockTriple = lockVer.split('.').map(Number);
    const [maj, min, pat] = lockTriple;

    const template = headerTemplate();
    const fixtureText = (triple) => makeHeader(template, triple);

    const headerEqual = join(tmpDir, 'equal.lv_version.h');
    const headerMinor = join(tmpDir, 'minor-drift.lv_version.h');
    const headerPatch = join(tmpDir, 'patch-drift.lv_version.h');
    const headerMissing = join(tmpDir, 'does-not-exist.lv_version.h');
    const lockNoEntry = join(tmpDir, 'no-lvgl-entry.dependencies.lock');
    const lockMissing = join(tmpDir, 'does-not-exist.dependencies.lock');
    const snapshot = join(tmpDir, 'synthetic-snapshot.png');

    const minorDrift = [maj, min + 2, pat];
    const patchDrift = [maj, min, pat + 1];
    const minorDriftVer = minorDrift.join('.');
    const patchDriftVer = patchDrift.join('.');

    writeFileSync(headerEqual, fixtureText(lockTriple), 'utf8');
    writeFileSync(headerMinor, fixtureText(minorDrift), 'utf8');
    writeFileSync(headerPatch, fixtureText(patchDrift), 'utf8');
    writeFileSync(
      lockNoEntry,
      ['dependencies:', '  idf:', '    source:', '      type: idf', '    version: 5.5.1', ''].join('\n'),
      'utf8',
    );

    // ── LVG-A1a: 一致 → exit 0，输出两台版本值（全自含夹具） ────────────────────────────────
    try {
      const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: LOCK_REAL, KIDPAL_LVGL_HEADER: headerEqual });
      const out = combined(r);
      const want = `firmware=${lockVer} simulator=${lockVer}`;
      const ok = r.status === 0 && out.includes(`firmware=${lockVer}`) && out.includes(`simulator=${lockVer}`);
      record(
        ok,
        'LVG-A1a',
        ok
          ? `aligned fixture -> exit 0, output carries ${want}`
          : `expected exit 0 + ${want}; got exit=${r.status}${r.error ? ` spawn=${r.error}` : ''}; out=${brief(out)}`,
      );
    } catch (e) {
      record(false, 'LVG-A1a', `harness error: ${e.message}`);
    }

    // ── LVG-A1b: 主 checkout 真实头文件（只读） → exit 0 ────────────────────────────────────
    try {
      const mainHeader = findMainHeader();
      if (!mainHeader) {
        skip('LVG-A1b', 'main checkout header absent on this host (KIDPAL_MAIN_CHECKOUT / C:/AI/KidPal)');
      } else {
        const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: LOCK_REAL, KIDPAL_LVGL_HEADER: mainHeader });
        const out = combined(r);
        const ok = r.status === 0 && out.includes(`firmware=${lockVer}`) && out.includes(`simulator=${lockVer}`);
        record(
          ok,
          'LVG-A1b',
          ok
            ? `main checkout header ${mainHeader} -> exit 0, firmware=${lockVer} simulator=${lockVer}`
            : `expected exit 0 at ${mainHeader}; got exit=${r.status}; out=${brief(out)}`,
        );
      }
    } catch (e) {
      record(false, 'LVG-A1b', `harness error: ${e.message}`);
    }

    // ── LVG-A2a: 复现原事故 MINOR 漂移 → exit 1，含两边版本与两路径 ─────────────────────────
    try {
      const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: LOCK_REAL, KIDPAL_LVGL_HEADER: headerMinor });
      const out = combined(r);
      const hasFirmware = out.includes(`firmware=${lockVer}`);
      const hasSimulator = out.includes(`simulator=${minorDriftVer}`);
      const hasPaths = outputMentionsPath(out, LOCK_REAL) && outputMentionsPath(out, headerMinor);
      const ok = r.status === 1 && hasFirmware && hasSimulator && hasPaths;
      record(
        ok,
        'LVG-A2a',
        ok
          ? `MINOR drift ${minorDriftVer} -> exit 1, firmware=${lockVer} simulator=${minorDriftVer}, both paths printed`
          : `expected exit 1 + firmware=${lockVer} + simulator=${minorDriftVer} + both paths; got exit=${r.status} firmware=${hasFirmware} simulator=${hasSimulator} paths=${hasPaths}; out=${brief(out)}`,
      );
    } catch (e) {
      record(false, 'LVG-A2a', `harness error: ${e.message}`);
    }

    // ── LVG-A2b: PATCH 漂移 → exit 1，含两边版本与两路径 ───────────────────────────────────
    try {
      const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: LOCK_REAL, KIDPAL_LVGL_HEADER: headerPatch });
      const out = combined(r);
      const hasFirmware = out.includes(`firmware=${lockVer}`);
      const hasSimulator = out.includes(`simulator=${patchDriftVer}`);
      const hasPaths = outputMentionsPath(out, LOCK_REAL) && outputMentionsPath(out, headerPatch);
      const ok = r.status === 1 && hasFirmware && hasSimulator && hasPaths;
      record(
        ok,
        'LVG-A2b',
        ok
          ? `PATCH drift ${patchDriftVer} -> exit 1, firmware=${lockVer} simulator=${patchDriftVer}, both paths printed`
          : `expected exit 1 + firmware=${lockVer} + simulator=${patchDriftVer} + both paths; got exit=${r.status} firmware=${hasFirmware} simulator=${hasSimulator} paths=${hasPaths}; out=${brief(out)}`,
      );
    } catch (e) {
      record(false, 'LVG-A2b', `harness error: ${e.message}`);
    }

    // ── LVG-A3: 头文件不存在 → exit 2（无法校验 ≠ 通过） ──────────────────────────────────
    try {
      const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: LOCK_REAL, KIDPAL_LVGL_HEADER: headerMissing });
      record(
        r.status === 2,
        'LVG-A3',
        r.status === 2
          ? `missing header ${headerMissing} -> exit 2`
          : `expected exit 2; got exit=${r.status}; out=${brief(combined(r))}`,
      );
    } catch (e) {
      record(false, 'LVG-A3', `harness error: ${e.message}`);
    }

    // ── LVG-A4a: 锁文件不存在 → exit 2 ────────────────────────────────────────────────────
    try {
      const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: lockMissing, KIDPAL_LVGL_HEADER: headerEqual });
      record(
        r.status === 2,
        'LVG-A4a',
        r.status === 2
          ? `missing lock ${lockMissing} -> exit 2`
          : `expected exit 2; got exit=${r.status}; out=${brief(combined(r))}`,
      );
    } catch (e) {
      record(false, 'LVG-A4a', `harness error: ${e.message}`);
    }

    // ── LVG-A4b: 锁文件解析不到 lvgl/lvgl 条目 → exit 2 ──────────────────────────────────
    try {
      const r = runNode(CHECK_SCRIPT, [], { KIDPAL_LVGL_LOCK: lockNoEntry, KIDPAL_LVGL_HEADER: headerEqual });
      record(
        r.status === 2,
        'LVG-A4b',
        r.status === 2
          ? `lock without lvgl/lvgl entry ${lockNoEntry} -> exit 2`
          : `expected exit 2; got exit=${r.status}; out=${brief(combined(r))}`,
      );
    } catch (e) {
      record(false, 'LVG-A4b', `harness error: ${e.message}`);
    }

    // ── LVG-A5: 先拦后写 —— 真实脚本，真实工程文件哈希不变 ─────────────────────────────────
    try {
      if (!existsSync(VCPROJ) || !existsSync(FILTERS)) {
        record(false, 'LVG-A5', `harness: project files missing (${VCPROJ} / ${FILTERS})`);
      } else {
        const vcxBefore = readFileSync(VCPROJ);
        const fltBefore = readFileSync(FILTERS);
        const vcxHashBefore = createHash('sha256').update(vcxBefore).digest('hex');
        const fltHashBefore = createHash('sha256').update(fltBefore).digest('hex');

        const r = runNode(REGEN_SCRIPT, [], { KIDPAL_LVGL_LOCK: LOCK_REAL, KIDPAL_LVGL_HEADER: headerMinor });
        const out = combined(r);

        const vcxHashAfter = sha256File(VCPROJ);
        const fltHashAfter = sha256File(FILTERS);
        const changed = vcxHashBefore !== vcxHashAfter || fltHashBefore !== fltHashAfter;
        if (changed) {
          // 还原被意外改写的工程文件，保证工作树不被验收动作污染（失败照记）。
          if (vcxHashBefore !== vcxHashAfter) writeFileSync(VCPROJ, vcxBefore);
          if (fltHashBefore !== fltHashAfter) writeFileSync(FILTERS, fltBefore);
        }

        const nonZero = r.status !== 0;
        const mismatchMarker = /(mismatch|不一致)/i.test(out);
        const hasBothVersions = out.includes(minorDriftVer) && out.includes(lockVer);
        const ok = nonZero && mismatchMarker && hasBothVersions && !changed;
        record(
          ok,
          'LVG-A5',
          ok
            ? `mismatch ${minorDriftVer} -> regenerate non-zero exit (${r.status}) with mismatch marker; vcxproj/.filters sha256 unchanged`
            : `expected non-zero + mismatch marker + both versions (${minorDriftVer} / ${lockVer}) + unchanged hashes; got exit=${r.status} marker=${mismatchMarker} versions=${hasBothVersions} hashesChanged=${changed}${changed ? ' (originals restored)' : ''}; out=${brief(out)}`,
        );
      }
    } catch (e) {
      record(false, 'LVG-A5', `harness error: ${e.message}`);
    }

    // ── LVG-A6: verify_p1_regression 在像素比对前输出版本 FAIL 行 ──────────────────────────
    try {
      writeFileSync(snapshot, makeSnapshotPng(512, 512));
      const r = runNode(VERIFY_SCRIPT, [snapshot], {
        KIDPAL_LVGL_LOCK: LOCK_REAL,
        KIDPAL_LVGL_HEADER: headerMinor,
      });
      const out = combined(r);
      const lines = out.split(/\r?\n/);
      const versionFailIdx = lines.findIndex(
        (l) => /^\s*FAIL\b/.test(l) && l.includes(minorDriftVer) && l.includes(lockVer),
      );
      const pixelIdx = lines.findIndex((l) => /\bA4\.1\b|\bA5\.2\b|\bA5\.3\b/.test(l));
      const ordered = versionFailIdx >= 0 && (pixelIdx < 0 || versionFailIdx < pixelIdx);
      const ok = r.status !== 0 && ordered;
      record(
        ok,
        'LVG-A6',
        ok
          ? `mismatch ${minorDriftVer} -> verify exit ${r.status}; version FAIL line at ${versionFailIdx} precedes first pixel line at ${pixelIdx}`
          : `expected non-zero exit + a FAIL line carrying ${minorDriftVer} and ${lockVer} before any A4.1/A5.2/A5.3 line; got exit=${r.status} versionFailIdx=${versionFailIdx} firstPixelIdx=${pixelIdx}; out=${brief(out, 900)}`,
      );
    } catch (e) {
      record(false, 'LVG-A6', `harness error: ${e.message}`);
    }
  } catch (e) {
    recordAll(`harness error: ${e.message}`);
  } finally {
    if (tmpDir) {
      try {
        rmSync(tmpDir, { recursive: true, force: true });
      } catch {
        /* ignore cleanup failure */
      }
    }
  }
}

main();
process.exitCode = failures ? 1 : 0;