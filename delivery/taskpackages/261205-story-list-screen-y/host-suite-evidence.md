# host suite 证据 · 261205-story-list-screen-y（SLSY-A1 must-stay-green）

- **命令**（WSL Ubuntu-24.04，仓根 `/mnt/c/AI/KidPal-pod-m2`）：
  `bash firmware/main/test/host_app/espidf_wsl.sh build && ./firmware/main/test/host_app/build/host_infra_test.elf`
- **结果**：`BUILD_EXIT=0`；**344 Tests / 3 Failures / 0 Ignored**。
- **3 Failures = 既有存量美术锚（非本包责任）**：`p1_auxbar_style.acceptance.c` AB-A1（ic_batt_15 原生直出）/ AB-A2（ic_thermo_12 落位）/ AB-A4（ic_wifi_14 消耗点）——与 W0-2 冻结 floor 同型同数（344/3 的 3 条红）。
- **本包目标面全绿、零新增红**：`story_page_v2.acceptance.c`（SPV2-A2 分屏指示逐字 / SPV2-B1 真帧 / story_list_rows4 复用键）与 `story_typography.acceptance.c`（STY-A1/A7 + 列表分屏不随动 + 复用键守卫）两族全 PASS。
- **编译证据**：改动文件 `firmware/main/display/story_page.c` 在 host build 中真实编译进 `host_infra_test.elf`（编译 exit 0），常量改值不破坏编译。
- 量测：2026-12-06，工作树含 fixer 单常量 diff（story_page.c:67 262→244）；量测者 = planner（read-only 验证）。
- 结论：**SLSY-A1 成立**（既有套件零新增红）。承重判分位 SLSY-X3（真机目检纵向可见性）待 human 持板。