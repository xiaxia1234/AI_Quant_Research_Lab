# AI Quant Research Lab

AQL 是量化研究工程。当前交付为 G0 工程骨架。

包源码位于 `src/aql/`，阶段文档与正式基线位于 `docs/`。`configs/`、`schemas/` 和 `tests/` 下的预留目录供相应阶段使用。

项目声明兼容 CPython 3.10 及以上。建议本地和服务器使用 CPython 3.13。在项目根目录，先用已装有 setuptools 和 wheel 的基础解释器将 Wheel 构建至 `dist/`，再用同版本的隔离环境离线安装并验证导入：

    python -m venv .venv
    python -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir dist .
    .venv\Scripts\python.exe -m pip install --no-index --no-deps dist/aql-0.0.0-py3-none-any.whl
    .venv\Scripts\python.exe -B -c "import aql; print(aql.__file__)"

Linux 使用 `.venv/bin/python`。工程复核 ZIP 随附的 Wheel 同样位于 `aql/dist/`，解压后可直接执行安装步骤。本次实际环境与验收记录见 [G0 实施与检查记录](docs/G0实施与检查记录.md)。

G0 范围为包结构、项目元数据和基础环境。G1 须经 A 后续授权。
