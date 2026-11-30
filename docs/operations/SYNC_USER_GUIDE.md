# 开发/同步解耦执行说明 V1.0

ci/sync_remote.py是单次同步辅助程序，不是后台研发协调器。A在每个重要模块本地开发/测试/diff/commit完成后调用一次；失败记录后调度下一研发任务。没有自动无限重试、账号切换、配置变更或付费。

```text
python ci/sync_remote.py
python ci/sync_remote.py --attempt --record
```

不带--attempt仅本地inventory，不访问网络；优先用本地origin/当前分支tracking作比较，缺失才用本地main，全部明确非实时远程证据。--attempt才读取remote refs，验证读取和唯一实际push地址均为授权私有仓库，要求remote main/目标分支SHA在当前提交祖先链；未知对象/分叉停止同步，不自动fetch/rebase/merge。

普通push源固定为核查时SHA，不使用可能被并行任务移动的HEAD；最多一次push并用ls-remote核对目标分支。branch push成功不等于main合并；独立记录main_equals_head/main_review_pending，不替用户终审。

--record追加被忽略的artifacts/operations/sync-events.jsonl，保存时间、SHA、错误和队列；受版本管理PENDING_SYNC.json是带观察时间的快照。程序用state报告同步成功/失败（同步网络失败不作为本地研发退出开关），调用方不能只凭退出码判断已上传。development_continues是调度政策字段，不表示程序自己运行下一开发任务。

安全反例覆盖网络读取失败、实际push失败仅一次、地址不符/多个pushurl拒绝、历史不兼容停止同步、已同步不push、push成功但验证不符不得清空队列、累计上传和本地inventory不触网。未保证跨进程强制每模块一次或服务端分支保护；这仍由A调度与用户审查制度管理。
