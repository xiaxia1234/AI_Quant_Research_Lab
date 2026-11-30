# Agent状态

A（CEO）：组织M0补证、授权和G1计划/代码集成，不代替B2研究判断。
B（CTO，子任务b_m0_review）：负责src/aql与tests/g1工程实现，不写共享文档/CI、不自行提交。
B2（CRO，子任务b2_m0_review）：只读研究与需求复核，反馈给A归档。

Agent状态取决于当前对话：用户输入中断可停止子任务，恢复必须先list_agents和检查部分文件。没有跨关闭对话的守护运行承诺。
