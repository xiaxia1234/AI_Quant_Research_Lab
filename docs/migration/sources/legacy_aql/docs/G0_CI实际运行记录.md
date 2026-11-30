# AQL G0 GitHub Actions 实际运行记录

- [运行 #1（ID 46348708663）](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663)
- 被测提交：`ba6c11726c845fc803f3191b6705caae8ebbde23`，分支 `main`。
- 总体结果：已完成，8/8 成功。各任务完整输出见下方日志，访问需要私有仓库权限。

| CPython | Windows | Linux |
|---|---|---|
| 3.10 | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005897) | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005344) |
| 3.11 | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005627) | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005725) |
| 3.12 | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005698) | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005570) |
| 3.13 | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005493) | [通过](https://github.com/xiaxia1234/automated_trading/actions/runs/46348708663/job/141617005724) |

各组合均运行 Wheel 构建、隔离环境离线安装、8 个包导入、安装路径与初始化文件检查、依赖元数据检查及 pip check。本记录更新此前补充记录中尚未运行 CI 的状态。归档中的报告与 Wheel 作为验收材料随附，被测源码以运行记录的提交为准。

授权链由 A 核实。G0 最终验收及 G1 独立授权仍待 A 确认。
