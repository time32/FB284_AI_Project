# 验证记录

验证日期为 2026-12-14，基于主分支 `02f554de2d0716711c48c0702ad8d0d6f913a004` 的本地改进分支。

## 环境

Windows，Python 3.12.3，项目独立虚拟环境。测试安装的主要依赖为 numpy 2.5.5、pandas 2.3.3、pyqtgraph 0.14.0、PyQt5 5.15.11、Pillow 12.3.0。

## 已执行

| 检查 | 结果 |
| --- | --- |
| `python -m unittest discover -s tests -v` | 20 项通过，进程正常退出 |
| `python tools/check_tk_startup.py` | 2 项通过，计算器和状态面板使用真实隐藏窗口启动 |
| `python -m py_compile FB284calculate_AI.py gui_AI.py draw.py tools/render_demo.py tools/check_tk_startup.py` | 通过 |
| `python -m pip check` | 无依赖冲突 |
| `python tools/render_demo.py` | 基于 500 行合成数据生成截图，并完成视觉检查 |
| `git diff --check` | 通过 |

回归覆盖电子齿轮约分、机械与线性/旋转换算、反馈速度、时间计算、状态字十进制/十六进制输入、CSV 读取精度、高低字合并、通道切换、采样间隔、后台线程结束和旧线程结果。

波形保真检查使用 400004 行数据，在下标 1 和最后一行分别加入单采样点正负脉冲。验证完整源数据和实际显示数据均保留这两个值。Qt 回调异常也会使测试失败。

## 发现与修复

- 可选 pywin32 的无条件导入使普通波形启动失败，已保留为可选导入。
- 中文虚拟环境路径下 Qt 默认插件路径可能失真，已在默认路径不存在时从 PyQt5 安装位置补充。
- float32 会舍入部分 32 位位置值，读取、合并和时间轴改用 float64。
- 使用 PlotDataItem 的视图裁剪，保留全部采样点。未启用自动降采样，以避免不完整尾部分组被省略。
- 强制终止后台线程可导致解释器退出停滞，改为请求中断并等待线程自然结束，旧线程结果不再覆盖当前缓存。

## 尚未验证

本地没有执行真实 PLC 或驱动器联调，也没有执行 Microsoft Word COM 读取路径。没有进行真实现场大文件的性能基准测试。关闭窗口时，如果文件读取尚未完成，会等待读取线程结束。

GitHub Actions 已配置 Windows / Python 3.10 和 3.12。远端运行结果需要在推送后查看。本地仅验证了 Python 3.12.3，不将配置等同于已通过远端测试。
