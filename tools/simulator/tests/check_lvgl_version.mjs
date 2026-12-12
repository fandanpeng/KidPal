// check_lvgl_version.mjs
//
// Owner: tools/simulator (dev-loop, TaskPackage 261212-simulator-lvgl-version-gate)
// Purpose: 机械校验「模拟器 LVGL 版本 == 固件 LVGL 组件锁版本」这条既有约束
//          （docs/architecture.md:130，锁 9.3.x）。三段版本 MAJOR.MINOR.PATCH 完全相等才算通过，
//          只做「模拟器 == 固件锁」的关系比对，不把具体版本号写死进脚本（规格与脚本不做成两个事实源）。
// 基准: firmware/dependencies.lock 中 `lvgl/lvgl` 条目的 version（入库件，任何 checkout 都存在）。
//      不取 firmware/main/idf_component.yml 的版本范围（那是意图不是实际版本），
//      也不单独依赖 firmware/managed_components/lvgl__lvgl/lv_version.h（被忽略的本地构建产物）。
// 三值退出: 0 = 三段一致；1 = 不一致；2 = 无法校验（头文件/锁文件缺失，或解析不到版本）——恒不把「无法校验」当「通过」。
// 路径覆盖: 环境变量 KIDPAL_LVGL_LOCK / KIDPAL_LVGL_HEADER 可覆盖两输入路径（验收用夹具注入，不改真实目录与真实锁文件）；
//          默认 <repo>/firmware/dependencies.lock 与 <repo>/tools/simulator/LvglPlatform/lvgl/lv_version.h，
//          仓根由本脚本自身位置推导，不依赖调用 cwd。
// 复用: 导出 checkLvglVersion() / formatMessage()，供 regenerate-vcxproj-lvgl.mjs（任何写入之前）与
//      verify_p1_regression.mjs（像素比对之前）以同一套路径入口/判定规则调用，不另造第三套路径入口。
// 用法: node tools/simulator/tests/check_lvgl_version.mjs
// 依赖: 仅 node 内置模块（fs / path / url），不引第三方依赖，可在 Git Bash 下跑。
import { readFileSync, existsSync } from 'fs';
import { join, dirname, resolve } from 'path';
import { fileURLToPath } from 'url';

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(HERE, '..', '..', '..'); // tools/simulator/tests -> 仓根

const DEFAULT_LOCK = join(REPO_ROOT, 'firmware', 'dependencies.lock');
const DEFAULT_HEADER = join(REPO_ROOT, 'tools', 'simulator', 'LvglPlatform', 'lvgl', 'lv_version.h');

// 从 dependencies.lock 中 `dependencies:` 下 `lvgl/lvgl:` 条目解析三段版本（与验收件同一解析规则）。
function parseLockVersion(text) {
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

// 从 lv_version.h 解析 LVGL_VERSION_MAJOR / MINOR / PATCH 三段版本。
function parseHeaderVersion(text) {
  const grab = (key) => {
    const m = text.match(new RegExp(`#define\\s+LVGL_VERSION_${key}\\s+(\\d+)`));
    return m ? m[1] : null;
  };
  const major = grab('MAJOR');
  const minor = grab('MINOR');
  const patch = grab('PATCH');
  if (major == null || minor == null || patch == null) return null;
  return `${major}.${minor}.${patch}`;
}

// 判定函数：输入（可选）锁文件路径与头文件路径，缺省走环境变量再走仓内默认。
// 返回 { status, firmwareVersion, simulatorVersion, lockPath, headerPath, detail }。
export function checkLvglVersion(opts = {}) {
  const lockPath = opts.lockPath || process.env.KIDPAL_LVGL_LOCK || DEFAULT_LOCK;
  const headerPath = opts.headerPath || process.env.KIDPAL_LVGL_HEADER || DEFAULT_HEADER;

  let firmwareVersion = null;
  let simulatorVersion = null;

  if (!existsSync(lockPath)) {
    return {
      status: 2,
      firmwareVersion,
      simulatorVersion,
      lockPath,
      headerPath,
      detail: `lock file not found: ${lockPath}`,
    };
  }
  let lockText;
  try {
    lockText = readFileSync(lockPath, 'utf8');
  } catch (e) {
    return {
      status: 2,
      firmwareVersion,
      simulatorVersion,
      lockPath,
      headerPath,
      detail: `cannot read lock file (${lockPath}): ${e.message}`,
    };
  }
  firmwareVersion = parseLockVersion(lockText);
  if (!firmwareVersion) {
    return {
      status: 2,
      firmwareVersion,
      simulatorVersion,
      lockPath,
      headerPath,
      detail: `no lvgl/lvgl version found in lock file: ${lockPath}`,
    };
  }

  if (!existsSync(headerPath)) {
    return {
      status: 2,
      firmwareVersion,
      simulatorVersion,
      lockPath,
      headerPath,
      detail: `simulator header not found: ${headerPath}`,
    };
  }
  let headerText;
  try {
    headerText = readFileSync(headerPath, 'utf8');
  } catch (e) {
    return {
      status: 2,
      firmwareVersion,
      simulatorVersion,
      lockPath,
      headerPath,
      detail: `cannot read header (${headerPath}): ${e.message}`,
    };
  }
  simulatorVersion = parseHeaderVersion(headerText);
  if (!simulatorVersion) {
    return {
      status: 2,
      firmwareVersion,
      simulatorVersion,
      lockPath,
      headerPath,
      detail: `no LVGL_VERSION_MAJOR/MINOR/PATCH in header: ${headerPath}`,
    };
  }

  const aligned = firmwareVersion === simulatorVersion;
  return {
    status: aligned ? 0 : 1,
    firmwareVersion,
    simulatorVersion,
    lockPath,
    headerPath,
    detail: aligned ? 'aligned' : 'mismatch',
  };
}

// 把判定结果渲染成一段带两边版本与两个文件路径的文本，供 CLI 与调用方复用。
// status 0/1 时必定包含 `firmware=<ver>` 与 `simulator=<ver>`（等号后无空格）；
// status 1 时首行带 `mismatch` 标记（A5 的 /mismatch|不一致/i 判据）。
export function formatMessage(result) {
  const { status, firmwareVersion, simulatorVersion, lockPath, headerPath, detail } = result;
  const lines = [];
  if (status === 0) {
    lines.push(`LVGL version check OK: firmware=${firmwareVersion} simulator=${simulatorVersion}`);
  } else if (status === 1) {
    lines.push(`LVGL version mismatch: firmware=${firmwareVersion} simulator=${simulatorVersion}`);
  } else {
    lines.push(`LVGL version check cannot verify (status=${status}): ${detail}`);
  }
  lines.push(`  lock:   ${lockPath}`);
  lines.push(`  header: ${headerPath}`);
  return lines.join('\n');
}

function normalizeForCompare(p) {
  return resolve(p).replace(/\\/g, '/').toLowerCase();
}

function isDirectExecution() {
  const entry = process.argv[1];
  if (!entry) return false;
  try {
    return normalizeForCompare(fileURLToPath(import.meta.url)) === normalizeForCompare(entry);
  } catch {
    return false;
  }
}

// 被直接执行时作为 CLI：按三值退出（0 一致 / 1 不一致 / 2 无法校验）。
if (isDirectExecution()) {
  const result = checkLvglVersion();
  const msg = formatMessage(result);
  if (result.status === 0) console.log(msg);
  else console.error(msg);
  process.exit(result.status);
}