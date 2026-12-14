# EPOS Calculator Pro & Drive Monitor

面向工业自动化工程师的 FB284 / EPOS 参数计算、报文位解析和离线波形分析工具。

A Python desktop toolkit for EPOS parameter calculations, drive control/status word inspection, and recorded waveform analysis.

## 功能

| 模块 | 功能 | 启动入口 |
| --- | --- | --- |
| EPOS 计算器 | 电子齿轮比、机械比、LU 换算、设定和反馈速度、加减速时间 | `FB284calculate_AI.py` |
| 驱动状态面板 | STW / ZSW 等字段的位解析、十六进制输入、状态对比、报文参考 | 计算器中的“状态监控”按钮 |
| 波形分析器 | 数值 CSV 导入、分轴显示、光标、统计、高低字合并 | `draw.py` 或状态面板中的波形工具按钮 |

状态面板通过手动输入解释数据，波形模块读取本地记录文件。当前版本没有 PLC 或驱动器的实时通信接口。

## 安装与启动

建议使用 Windows 和 Python 3.10–3.12。计算器与状态面板使用 Tkinter，波形分析器使用 PyQt5。完整依赖列在 `requirements.txt` 中。

在 PowerShell 中运行以下命令。使用虚拟环境的 Python 路径，无需修改脚本执行策略。

```powershell
git clone https://github.com/time32/FB284_AI_Project.git
cd FB284_AI_Project
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe FB284calculate_AI.py
```

单独打开波形分析器可运行以下命令。

```powershell
.\.venv\Scripts\python.exe draw.py
```

计算器和状态面板的基本位解析无需安装波形依赖。Pillow 用于图示查看。Word COM 读取路径是可选功能，需要 Windows、可用的 Microsoft Word 和 `requirements-word.txt` 中的依赖。普通 CSV 无需 Word。

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-word.txt
```

Linux 上需安装发行版提供的 Tk 包才能运行计算器，例如 Ubuntu 的 `python3-tk`。Windows 特定的 Word COM 功能在其他平台不可用。

## 快速体验

### EPOS 计算

可使用下列输入检查当前实现的换算结果。

| 输入 | 示例值 |
| --- | --- |
| 编码器分辨率 | 8388608 |
| 电子齿轮比分子 / 分母 | 8388608 / 10000 |
| 机械比分子 / 分母 | 10 / 1 |
| 丝杠导程 | 10 mm |
| 设定速度 | 600，单位为 1000 LU/min |
| 速度倍率 | 100% |

对应的电机速度为 60 RPM，负载线速度为 1 mm/s，电机单圈位置指令为 10000 LU。[计算说明](docs/calculations.md)记录了当前代码的公式、单位和测试范围。

### 状态字

在状态面板中输入 `16#0401`、`0x401` 或 `1025`，可查看第 0 位和第 10 位的状态。点击位行可切换数值，打开对比窗口可比较两个数值。

### 波形

运行 `draw.py`，点击“导入”并选择 [`examples/demo_waveform.csv`](examples/demo_waveform.csv)。将“采样(ms)”设为 `2.000`。时间轴按行号乘以采样间隔生成，每一列作为一个信号。

示例包含合成速度、状态字和位置高低字，便于体验显示与合并功能。它不代表真实设备采集结果。使用“合并数据”可将 `Position_High` 和 `Position_Low` 合并成有符号 32 位位置值。

CSV 的首行为列名，后续行为数值，使用逗号分隔，支持 UTF-8 和 GBK 编码。`.txt` 扩展名也可选择，但普通读取路径仍要求相同的逗号分隔格式。空单元格会成为缺失值。

![合成示例波形](docs/images/waveform-demo.png)

## 开发与验证

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe tools/check_tk_startup.py
.\.venv\Scripts\python.exe -m py_compile FB284calculate_AI.py gui_AI.py draw.py
```

波形测试使用 Qt 的离屏模式，不会打开桌面窗口。测试覆盖计算示例、状态字输入、32 位值精度、窄脉冲、字合并和视图切换。[验证记录](docs/validation.md)说明本地执行结果及尚未覆盖的环境。GitHub Actions 配置会在推送或 PR 时执行测试。

## 贡献与维护

欢迎提交可复现的 Bug、匿名化样例或 PR。请阅读 [贡献说明](CONTRIBUTING.md)、[维护计划](docs/maintenance.md)和[变更记录](CHANGELOG.md)。

项目处于早期阶段，目前没有已确认的外部用户或部署案例。欢迎通过 Issue 提供真实反馈。

## 参考与许可

本项目独立维护。FB284 / SINA_POS 和标准报文 111 的背景可参考 [Siemens SINAMICS 功能块资料](https://support.industry.siemens.com/cs/ww/en/view/109475044)。测试验证当前软件行为，设备应用仍需按具体驱动器手册核对参数和单位。

原创代码采用 [MIT 许可证](LICENSE)。已有图示等材料的来源和授权状态见 [第三方材料说明](THIRD_PARTY_NOTICES.md)。
