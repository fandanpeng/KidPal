"""Frozen acceptance tests — 261210-schedule-skill-period-7-align（SPA-A1..A5，server-only 纯文本断言）
(subsystem: server/deploy/openclaw-skills/{workspace-kidpal,workspace-main}/kidpal-schedule-answer/SKILL.md
取数列范围 第6节 → 第7节 + 第7节 = 兴趣课 映射；TaskPackage =
delivery/taskpackages/261210-schedule-skill-period-7-align/taskpackage.json；
技术权威 = 同目录 plan.md §4 断言种子 / §5 红基线策略 / §11 测试纪律；
上游 = docs/debt/tech/TECH-261030-schedule-answer-skill-period-stale.md)。

背景：live `/opt/kidpal/schedule.md` 自 2026-09-21 起为七节网格（`> 第7节 = 兴趣课`），
但两份 skill 第 2 步仍写「表列是 `第1节…第6节`」，模型按指令取数会把第7节当表外，
「下午第三节课是什么」「明天有什么课」在周一/二/四会漏答或答错。workspace-main/AGENTS.md
早在 2026-09-21 已是七节口径（`第1节…第7节`，下午第三节课 = 当天第7节）。本包把两份
skill 追平到同一口径：零代码、零契约、零 manifest、零 firmware diff。

===========================================================================
FROZEN OFFLINE CONTRACT（builder MUST implement；纯 python / 离线可跑 / 导入期零网络 I/O；
断言逐条对应 plan.md §4 断言种子 SPA-A1..A5）

  SPA-A1 · 主断言，行锚（test_spa_a1_…）：
    每份 SKILL.md 中含「表列是」的行恰 1 行，且该行同时含 `第1节…第7节` 与
    `第7节 = 下午第三节课 = 兴趣课`、且不含 `第6节`。行级锚（不是「全文某处出现即可」）
    —— 防止 builder 在文末追加一句更正、正文仍留旧的 `第1节…第6节`（假修）。
    现树红（该行为 `第1节…第6节`，无映射句）。

  SPA-A2 · 负锚，全文（test_spa_a2_…）：
    每份 SKILL.md 全文 `第6节` 计数 = 0。现树红（各 1 处，在 `第1节…第6节` 里）。

  SPA-A3 · 单源守卫，全文（test_spa_a3_…）：
    每份 SKILL.md 全文 `第1节…第7节` 计数 = 1（与 A1 互补：A1 管「正确行存在」，
    A3 管「只此一处」，防同一文件内双源漂移）。现树红（计数 0）。

  SPA-A4 · 第三份副本守卫 + 参照锚不回退（test_spa_a4_…）：
    (a) server/deploy/openclaw-skills/**/*.md 全文 `第1节…第6节` 合计计数 = 0
        （捕获任意第三份副本残留）；现树红（2 处陈旧命中，两份 skill）。
    (b) workspace-main/AGENTS.md 仍含 `第1节…第7节`（must-stay-green：2026-09-21
        已正确的参照锚不得被本包误改/回退）。

  SPA-A5 · 结构在场，must-stay-green（test_spa_a5_…）：
    每份 SKILL.md ① frontmatter 仍含 `name: "kidpal-schedule-answer"`；
    ② 「## 步骤」标题仍在；③ 「表列是」行仍在「## 步骤」节窗口内（防止改写时把
    第 2 步挪出流程结构 / 挪到验证・边界节之后）。现树绿，设计态须保持。

===========================================================================
强度申报（契约条目 / 决策 → 承载断言 → 性质档；口径见
.claude/references/acceptance-evidence.md「契约条目 ↔ 断言 的强度申报」节）：

  · D1（两份 skill 取数范围 1–6 → 1–7 + 第7节 = 兴趣课 映射）
      → test_spa_a1_…（行锚）+ test_spa_a2_…（全文负锚）+ test_spa_a3_…（单源）
      → 源锚代理。理由：本包交付物就是 skill 文本本身，「文本写明 ≠ LLM 遵循」
        的行为等价假设显式化——skill 措辞是否真的让模型取到第7节，归主线程部署轮
        真机 / live 探针目击（plan §9 SPA-X5），非本件自动断言对象。
  · D2（第三份副本守卫 + workspace-main/AGENTS.md 参照锚不回退）
      → test_spa_a4_…（(a) 全目录聚合负锚 + (b) 参照正锚）→ 源锚代理。
  · D5（契约 §2.2 样本表只列到第6节，本包不修）
      → dropped（decisionCoverage.landsIn = dropped；契约面禁写、且示例陈旧不动解析
        语义，schedule.py 网格解析 N-agnostic）。本件不钉——无断言承载即「契约样本表
        保持旧样」属预期，非缺陷。

缺口（强度低于 spec 要求处，逐条）：
  · LLM 行为遵循度（模型是否据新措辞把第7节取进「明天有什么课」）offline 不可机判，
    归主线程部署轮真机 / QQ 问一轮课表（含「下午第三节课」）复证——行为 seam
    （静态 skill 文本 → LLM 取数）的驱动方 = human live 轮，offline 侧 = 已申报盲区。

SPA-A5 措辞对账注记（与 plan §4 / taskpackage acceptance 字面的差异，显式登记）：
  plan §4 与 taskpackage SPA-A5 字面第三半写「`第7节` 出现在「## 步骤」之后正文」，
  但同时声明 A5「现树绿 / 设计态须保持」且红基线预期「1 passed（SPA-A5）」。二者对本
  冻结时点树自相矛盾：现树两份 SKILL.md 全文 `第7节` 计数 = 0（本件已实测，见下 RED
  基线），字面钉「第7节 出现在其后正文」会令 A5 现树红、破坏 must-stay-green 与 4F/1P
  预期形态。裁决：第7节 出现在正文由 SPA-A1（行锚：表列是行含 `第1节…第7节`）+ SPA-A3
  （全文恰一处 `第1节…第7节`）完整承载（正是 D1 落点），A5 只钉唯一独有的结构面——
  frontmatter name 在场 + 「## 步骤」标题在场 + 表列是行仍在该节窗口内（防第 2 步挪出
  流程结构）。此拆分不削弱覆盖（第7节正文覆盖 100% 落在 A1+A3），且令 A5 真正 must-stay-
  green。存疑项已随冻结回执回报 planner。

fixture 自含性声明：全部断言直读 repo 内三份文本制品（路径由 __file__ 显式推导仓根，
不依赖调用点 cwd——A4 全目录扫描亦显式传入 __file__ 推导的 SKILLS_DIR，禁依赖 cwd）；
无外部资产 / 时间真值 / 环境前提依赖（纯 str 断言，零第三方库、零网络）。两份 SKILL.md
与 AGENTS.md 不在场/为空 = infra 红、不 skip 静默通过。

Run protocol（文件名两点须 importlib 模式）:
  python -m pytest -q --import-mode=importlib -m "not live" acceptance/test_schedule_skill_period_align.acceptance.py
  （standalone: python 本文件）

RED 基线（冻结时点树，2026-12-10，builder 未动工，实跑实测）：本件 4 failed / 1 passed
—— SPA-A1/A2/A3/A4 设计态红（两份 skill 仍是 `第1节…第6节`），SPA-A5 must-stay-green
全绿。零 collection error。实测计数见文件尾 RED_BASELINE 常量与冻结回执。
"""

from __future__ import annotations

import unittest
from pathlib import Path

# 仓根由 __file__ 推导（本文件在 server/acceptance/，parents[2] = repo root；
# 与同目录既有冻结件同写法，零依赖调用点 cwd）。
REPO_ROOT = Path(__file__).resolve().parents[2]

SKILLS_DIR = REPO_ROOT / "server" / "deploy" / "openclaw-skills"
SKILL_KIDPAL = SKILLS_DIR / "workspace-kidpal" / "kidpal-schedule-answer" / "SKILL.md"
SKILL_MAIN = SKILLS_DIR / "workspace-main" / "kidpal-schedule-answer" / "SKILL.md"
AGENTS_MAIN = SKILLS_DIR / "workspace-main" / "AGENTS.md"

# 两份被读对象（workspace 标签, 路径）——A1/A2/A3/A5 逐份断言。
SKILL_TARGETS = (
    ("workspace-kidpal", SKILL_KIDPAL),
    ("workspace-main", SKILL_MAIN),
)

# 逐字锚串（plan §3 修法与 §4 断言种子逐字）。
TABLE_KEY = "表列是"                       # A1 行锚定位键
PERIOD_1_6 = "第1节…第6节"                  # A1/A4 待撤净的旧枚举
PERIOD_1_7 = "第1节…第7节"                  # A1/A3/A4(b) 新枚举
PERIOD_6 = "第6节"                         # A1 行内禁字 / A2 全文禁字
PERIOD_7 = "第7节"                         # （声明持有，供映射句比对参考）
PERIOD7_MAPPING = "第7节 = 下午第三节课 = 兴趣课"  # A1 映射句（含两处空格）
SKILL_NAME_ANCHOR = 'name: "kidpal-schedule-answer"'  # A5 frontmatter 锚
STEP_HEADING = "## 步骤"                    # A5 流程节标题

# 红基线实测（冻结时点 2026-12-10，实跑见回执）：4 failed / 1 passed / exit 1。
RED_BASELINE = "4 failed (SPA-A1/A2/A3/A4) / 1 passed (SPA-A5) / exit 1 / 0 collection error"


def _read_text(path: Path) -> str:
    """读取 UTF-8 文本；缺失 = 返回空串（由调用方 assertTrue 报 infra 红，不 skip）。"""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def _frontmatter(src: str) -> str:
    """取两条 `---` 之间的 frontmatter 文本；无法定位返回空串（A5 据此红）。"""
    lines = src.splitlines()
    try:
        first = lines.index("---")
        second = lines.index("---", first + 1)
    except ValueError:
        return ""
    return "\n".join(lines[first + 1:second])


def _step_bounds(lines):
    """返回「## 步骤」节的 (首行 idx, 下一 `## ` 标题 idx)；无该节返回 None。

    节窗口 = [start, end)，start 为标题行、end 为下一个 `## ` 标题行或 EOF。
    """
    start = None
    for i, line in enumerate(lines):
        if line.startswith(STEP_HEADING):
            start = i
            break
    if start is None:
        return None
    end = len(lines)
    for j in range(start + 1, len(lines)):
        if lines[j].startswith("## "):
            end = j
            break
    return start, end


class ScheduleSkillPeriodAlignAcceptance(unittest.TestCase):
    """261210-schedule-skill-period-7-align · SPA-A1..A5（server-only 纯文本断言，offline）。"""

    maxDiff = None

    def _src(self, path: Path, tag: str) -> str:
        src = _read_text(path)
        self.assertTrue(
            src.strip(),
            f"{tag} RED: {path} 不在场/为空 —— 被读 skill 镜像缺失（infra 红前置，"
            "非 skip：文件缺失即无法证明取数范围已对齐）。")
        return src

    # ----------------------------------------------------------------- #
    # SPA-A1 · 主断言：取数列范围行级锚（第1节…第7节 + 映射句，行内无第6节）
    # ----------------------------------------------------------------- #
    def test_spa_a1_period_range_is_seven_line_anchored(self):
        """coverage: SPA-A1, D1 — 每份 SKILL.md 含「表列是」的行恰 1 行，该行含
        `第1节…第7节` 与 `第7节 = 下午第三节课 = 兴趣课`、不含 `第6节`。
        行锚而非全文包含（防文末追加式假修）。guard-class: wording（源锚代理）。"""
        tag = "SPA-A1"
        for ws, path in SKILL_TARGETS:
            src = self._src(path, tag)
            table_lines = [l for l in src.splitlines() if TABLE_KEY in l]
            self.assertEqual(
                len(table_lines), 1,
                f"{tag} RED: {ws} SKILL.md 含「{TABLE_KEY}」的行应为恰 1 行，"
                f"实得 {len(table_lines)} 行 —— 取数指令行缺失/重复（plan §3 单行改写）。")
            line = table_lines[0]
            self.assertIn(
                PERIOD_1_7, line,
                f"{tag} RED: {ws}「{TABLE_KEY}」行缺新枚举 {PERIOD_1_7!r} —— "
                "取数列范围未追平七节网格（plan §3）。")
            self.assertIn(
                PERIOD7_MAPPING, line,
                f"{tag} RED: {ws}「{TABLE_KEY}」行缺映射句 {PERIOD7_MAPPING!r} —— "
                "「下午第三节课 = 第7节 = 兴趣课」口径未落（plan §3）。")
            self.assertNotIn(
                PERIOD_6, line,
                f"{tag} RED: {ws}「{TABLE_KEY}」行仍含旧枚举片段 {PERIOD_6!r} —— "
                "旧六节口径未撤净；行级锚要求该行内部同步改到七节（plan §3/§11）。")

    # ----------------------------------------------------------------- #
    # SPA-A2 · 负锚：全文 `第6节` 计数 = 0
    # ----------------------------------------------------------------- #
    def test_spa_a2_full_text_no_stale_period6(self):
        """coverage: SPA-A2, D1 — 每份 SKILL.md 全文 `第6节` 计数 = 0。
        独立方向的负向守卫（与 A1 不互替：A1 管目标行，A2 管全文任何残留出现）。"""
        tag = "SPA-A2"
        for ws, path in SKILL_TARGETS:
            src = self._src(path, tag)
            count = src.count(PERIOD_6)
            self.assertEqual(
                count, 0,
                f"{tag} RED: {ws} SKILL.md 全文仍含 {PERIOD_6!r} {count} 处 —— "
                "旧六节口径在正文别处残留（plan §4 A2）。")

    # ----------------------------------------------------------------- #
    # SPA-A3 · 单源守卫：全文 `第1节…第7节` 计数 = 1
    # ----------------------------------------------------------------- #
    def test_spa_a3_single_source_seven_period_enum(self):
        """coverage: SPA-A3, D1 — 每份 SKILL.md 全文 `第1节…第7节` 计数 = 1。
        与 A1 互补：A1 管「正确行存在」，A3 管「只此一处」，防同文件双源漂移。"""
        tag = "SPA-A3"
        for ws, path in SKILL_TARGETS:
            src = self._src(path, tag)
            count = src.count(PERIOD_1_7)
            self.assertEqual(
                count, 1,
                f"{tag} RED: {ws} SKILL.md 全文 {PERIOD_1_7!r} 计数应为 1，实得 {count} "
                "—— 新枚举缺位（0）或多源漂移（>1）（plan §4 A3）。")

    # ----------------------------------------------------------------- #
    # SPA-A4 · 第三份副本守卫 + workspace-main/AGENTS.md 参照锚不回退
    # ----------------------------------------------------------------- #
    def test_spa_a4_no_third_copy_and_agents_anchor(self):
        """coverage: SPA-A4, D2 — (a) openclaw-skills/**/*.md 全文 `第1节…第6节`
        合计计数 = 0（捕获任意第三份副本残留）；(b) workspace-main/AGENTS.md 仍含
        `第1节…第7节`（must-stay-green：已正确的参照锚不得被误改/回退）。"""
        tag = "SPA-A4"
        md_files = sorted(SKILLS_DIR.rglob("*.md"))
        self.assertTrue(
            md_files,
            f"{tag} RED: {SKILLS_DIR} 下无 *.md —— 扫描面缺失（infra 红前置）。")
        total = 0
        hits = []
        for p in md_files:
            c = _read_text(p).count(PERIOD_1_6)
            if c:
                hits.append(f"{p.relative_to(REPO_ROOT).as_posix()}:{c}")
            total += c
        self.assertEqual(
            total, 0,
            f"{tag} RED: openclaw-skills/**/*.md 全文 {PERIOD_1_6!r} 合计应为 0，"
            f"实得 {total}（命中: {hits}）—— 存在第三份陈旧副本或本包未改净"
            "（plan §4 A4 / §2 全目录恰 2 处口径）。")
        agents = self._src(AGENTS_MAIN, tag)
        self.assertIn(
            PERIOD_1_7, agents,
            f"{tag} RED: workspace-main/AGENTS.md 缺 {PERIOD_1_7!r} —— "
            "2026-09-21 已正确的七节参照锚被误改/回退（must-stay-green，plan §4 A4）。")

    # ----------------------------------------------------------------- #
    # SPA-A5 · 结构在场（must-stay-green）
    # ----------------------------------------------------------------- #
    def test_spa_a5_structure_preserved(self):
        """coverage: SPA-A5 — 每份 SKILL.md：frontmatter 含 name 锚、「## 步骤」标题
        在场、「表列是」行仍在该节窗口内（防第 2 步挪出流程结构）。现树绿，须保持。"""
        tag = "SPA-A5"
        for ws, path in SKILL_TARGETS:
            src = self._src(path, tag)
            fm = _frontmatter(src)
            self.assertIn(
                SKILL_NAME_ANCHOR, fm,
                f"{tag} RED: {ws} SKILL.md frontmatter 缺 {SKILL_NAME_ANCHOR!r} —— "
                "skill 身份锚被删/改名（plan §4 A5）。")
            lines = src.splitlines()
            bounds = _step_bounds(lines)
            self.assertIsNotNone(
                bounds,
                f"{tag} RED: {ws} SKILL.md 缺「{STEP_HEADING}」标题 —— 流程节被删/"
                "改名（plan §4 A5）。")
            start, end = bounds
            table_idx = [i for i, l in enumerate(lines) if TABLE_KEY in l]
            self.assertTrue(
                table_idx,
                f"{tag} RED: {ws} SKILL.md 无「{TABLE_KEY}」行 —— 第 2 步取数指令"
                "缺失（plan §4 A5）。")
            for i in table_idx:
                self.assertTrue(
                    start < i < end,
                    f"{tag} RED: {ws} SKILL.md「{TABLE_KEY}」行（第 {i + 1} 行）已挪出"
                    f"「{STEP_HEADING}」节窗口 [{start + 1}, {end}] —— 第 2 步被移出流程"
                    "结构（plan §4 A5 结构守卫）。")


if __name__ == "__main__":
    unittest.main()