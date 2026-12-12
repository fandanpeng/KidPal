# dispatch-progress · acceptance-author · 261212-home-env-battery-periodic-refresh

- 2026-12-12 读取输入：input-brief.md、plan.md（§7 技术方案优先）、taskpackage.json、time_sync.acceptance.c（原型）、red-baseline/{unity.h,runner.c,ts_red_r4_wrapper.sh}、板文件相关切片、host CMakeLists。
- 2026-12-12 独立脚本复核 §7.1 CRC/换算/取整向量全对（0x6665→25/截断24；0x4133→0；0x40E8→-1；0x1EB8→-24；湿 0x51EB→32、0x51EC→32、0x48F6→29；越界 0x0000→-45、0xFFFF→130）。
- 2026-12-12 落盘 firmware/main/test/env_refresh.acceptance.c（EBR-A1/A2 行为 + EBR-A3 结构，四个 weak 哨兵，er_ 前缀 static 辅助）。
- 2026-12-12 落盘 firmware/main/test/acceptance/red-baseline/ebr_red_wrapper.sh（本工作树路径；1a 哨兵形态 + 1b 强符号形态条件运行）。
- 2026-12-12 通道一实跑：gcc -std=c11 -Wall -Wextra -I. 编译零 error/零 warning；运行 3 Tests / 3 Failures（EBR-A1/A2 红于 weak 哨兵，EBR-A3 红于板文件未接线），红因全部=实现缺失。
- 2026-12-12 通道二实跑（冷构建）：建构建 exit 0；host_infra_test.elf 实跑 344 Tests / 3 Failures / 0 Ignored；3 红全部= p1_auxbar_style.acceptance.c 存量美术锚 AB-A1(:522)/AB-A2(:608)/AB-A4(:754)，无其它红。
- 完成：冻结件 + wrapper 落盘、两通道红基线确认。交付回执待发。