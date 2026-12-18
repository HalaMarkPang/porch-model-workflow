---
name: porch-model-workflow
description: 编排 Porch 的规划、方案审核与实施流程。默认由 GPT-6.3 Astra Medium 规划、Gemini 4 Hydrogen High 审核、Grok 4.7 High 实施，支持按阶段覆盖模型配置。
---

# Porch Model Workflow

将目标项目目录、原始需求与已知验证命令传给运行器。从当前加载的 Skill 目录定位脚本。较长需求可通过 `--task-file` 传入。

```bash
python3 /path/to/porch-model-workflow/scripts/run_workflow.py \
  --workdir /path/to/project \
  --test 'python3 -m unittest' \
  -- '为导出接口补充空结果处理，保持非空响应格式。'
```

运行器调用本地 Porch，各客户端使用自己的登录状态。Porch 位于 `PATH` 之外时，使用 `--porch` 指定可执行文件。需要人工确认时，传入 `--confirm-plan`。

用户指定其他客户端、模型或推理档位时，通过 `--profiles` 传入 JSON。例如 `{"agents":{"review":{"effort":"low"}}}` 只覆盖审核档位。`plan`、`review`、`execute` 均支持 `backend`、`model`、`effort`。更换 `backend` 时同时提供其模型 ID。

核对终端所示运行目录中的 `profiles.json`、`run.json` 与项目差异。审核阻断或格式无效时，流程在实施前结束。实施或测试失败时，先检查运行日志及已产生的改动。
