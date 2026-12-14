# 贡献说明

感谢你帮助改进 EPOS Calculator Pro & Drive Monitor。

## 报告问题

请通过 GitHub Issue 说明 Python 与操作系统版本、启动入口、复现步骤、预期结果和实际结果。涉及换算时请提供输入值、单位和预期值的推导或资料来源。波形问题可附上不含现场敏感信息的最小 CSV。

## 提交改动

1. 从 `main` 创建分支。
2. 安装 `requirements.txt`，保持计算器的基础运行路径不依赖 Qt。
3. 对影响计算、数据读取或绘图的改动补充针对性测试。
4. 运行 `python -m unittest discover -s tests -v`、`python tools/check_tk_startup.py` 和语法检查。
5. 在 PR 中说明问题、修改后的行为、验证方式及限制。

提交性能优化时，请提供数据规模、环境和测试方式，同时检查精度、尖峰、缺失值以及视图切换。真实数据不便分享时可使用合成数据复现。

请仅提交你有权提供的代码或资源，并明确同意原创贡献按照项目 MIT 许可证提供。已有第三方图示的授权状态记录在 `THIRD_PARTY_NOTICES.md`。
