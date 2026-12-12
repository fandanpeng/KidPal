# live-evidence · 261212-simulator-lvgl-version-gate

> 合并后实跑证据（LVG-A7）。Pod 工作树里没有模拟器的第三方库目录，模拟器工程在求值期就要导入它下面的属性文件，所以这一项只能在合并后于主 checkout 实跑；human 2026-12-12 在分流时接受了证据后置。执行者 = 主线程，日期 2026-12-12，位置 = `C:/AI/KidPal`（main，合并提交 `bc900cb8` 之后）。

## LVG-A7 · 模拟器工程的构建前版本校验目标

### 红：版本不一致时构建失败

用一份把次版本号改成 5 的样例头文件模拟「固件已升、模拟器没动」，只运行校验目标本身：

```
powershell -NoProfile -Command "& 'C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe' 'LvglWindowsSimulator.vcxproj' /t:KidpalLvglVersionGate /p:Configuration=Debug /p:Platform=x64 /p:KidpalLvglVersionHeader='C:\tmp\kidpal-lvg-a7\lv_version_mismatch.h' /nologo /v:minimal"
```

输出关键行（逐字）：

```
  LVGL version mismatch: firmware=9.3.0 simulator=9.5.0
    lock:   C:\AI\KidPal\tools\simulator\LvglWindowsSimulator\..\..\..\firmware\dependencies.lock
    header: C:\tmp\kidpal-lvg-a7\lv_version_mismatch.h
C:\AI\KidPal\tools\simulator\LvglWindowsSimulator\LvglWindowsSimulator.vcxproj(7319,5): error MSB3073: The command "node "C:\AI\KidPal\tools\simulator\LvglWindowsSimulator\..\tests\check_lvgl_version.mjs"" exited with code 1.
MSBUILD_EXIT=1
```

判定：PASS。MSBuild 退出码为 1，校验目标把两边版本和两个文件路径都打印了出来。

### 绿：正常构建通过

不做任何覆盖，按平时的方式构建整个模拟器工程：

```
powershell -NoProfile -Command "& 'C:\Program Files\Microsoft Visual Studio\2022\Community\MSBuild\Current\Bin\MSBuild.exe' 'LvglWindowsSimulator.vcxproj' /p:Configuration=Debug /p:Platform=x64 /m /nologo /v:minimal"
```

输出关键行（逐字）：

```
  LvglWindowsSimulator.vcxproj -> C:\AI\KidPal\tools\simulator\Output\Binaries\Debug\x64\LvglWindowsSimulator.exe
  LVGL version check OK: firmware=9.3.0 simulator=9.3.0
MSBUILD_EXIT=0
```

产物 `tools/simulator/Output/Binaries/Debug/x64/LvglWindowsSimulator.exe` 已重新生成（2026-12-12 16:03，8,121,856 字节）。构建过程中有若干条来自 freetype 第三方源码的 C4244 警告，与本次改动无关。

判定：PASS。新增的构建前目标没有破坏模拟器工程的求值与编译。

## 没有做的事

- 没有真的升级或降级任何一侧的 LVGL 版本；红态是用样例文件构造的。
- 没有验证「快照回归脚本在版本不一致时输出失败」在真实快照图上的表现（LVG-A6 在冻结验收里是用夹具验证的）。
