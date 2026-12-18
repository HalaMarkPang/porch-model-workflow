# Porch Model Workflow

Porch Model Workflow 是用于编排开发任务的 Agent Skill。它通过 Porch 调用本地 Codex、Antigravity 和 Grok Build CLI，依次完成规划、方案审核与代码实施，并运行调用方指定的验证命令。

## 解决的问题

跨客户端协作依赖两项条件。审核方需要同时获得原始需求和规划方案，执行方需要获得经批准的方案及审核意见。工作流固定每个阶段的输入与交付物，并以明确的审核结论控制实施是否启动。

## 工作机制

| 顺序 | 阶段 | 默认模型 | 交付物 |
| --- | --- | --- | --- |
| 1 | 规划 | GPT-6.3 Astra Medium | 根据原始需求与项目现状，确定变更范围、实施步骤和验收条件。 |
| 2 | 方案审核 | Gemini 4 Hydrogen High | 独立核对方案的可行性、兼容性及验收覆盖，给出结论与理由。 |
| 3 | 实施 | Grok 4.7 High | 在指定工作目录实施获批方案，记录改动及验证结果。 |

审核结论须为 `APPROVE` 或 `BLOCK`，并附理由。只有有效的 `APPROVE` 才允许进入实施。审核阻断、格式无效或客户端调用失败时，流程停止。实施完成后，运行器按传入顺序执行验证命令，任一命令返回非零退出码即记录为失败。

## 安装

运行环境为 macOS 或 Linux，需安装 Python 3.9 及以上版本、Porch 和三个本地 CLI。各客户端分别完成登录和权限验证。

| 客户端 | 订阅接入示例 | 登录命令与验证方式 |
| --- | --- | --- |
| Codex | ChatGPT Plus | 执行 `codex login`，再通过 `codex login status` 核验登录状态。[Codex 订阅说明](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) |
| Antigravity | Google AI Plus | 启动 `agy` 并完成登录，通过 `agy models` 核验是否列出 `gemini-4-hydrogen-high`。[Antigravity 套餐说明](https://antigravity.google/docs/plans/) |
| Grok Build | Grok Build Pro | 执行 `grok login --oauth`，在浏览器完成授权。以 `grok-4.7` 的实际调用结果核验模型权限。[Grok Build 终端说明](https://docs.grok.com/build/overview) |

桌面端和终端端的登录状态可能不同。模型可用性以当前 CLI 登录账号的模型清单和实际调用结果为准。[Antigravity CLI 安装说明](https://antigravity.google/docs/cli/tutorial/) · [Grok Build 安装说明](https://docs.grok.com/build/agents-window/help/getting-started/install)

默认规划调用 Codex CLI，模型 ID 为 `gpt-6.3-astra`，推理档位为 `medium`。使用 ChatGPT 登录时，Astra 需要 Codex CLI 0.177.1 或更高版本，并已对当前登录账号开放。可在 Codex CLI 中用 `/model` 确认可用模型。若当前账号暂时无法使用 Astra，可通过下方示例将规划切换为 GPT-6.2 Sol High。[Codex 模型与版本要求](https://help.openai.com/en/articles/20001354-choosing-a-model-in-chatgpt)

安装 Porch 后，在仓库根目录检查各客户端和运行器入口。[Porch 安装说明](https://github.com/CodeAlive-AI/pragmatic-orchestration/tree/main/skills/pragmatic-orchestration#install)

```bash
codex --version
agy --version
grok --version
python3 skills/porch-model-workflow/scripts/run_workflow.py --help
```

运行器默认从 `PATH` 解析 `porch`。通过 Codex Skill 安装 Porch 时，可传入 `--porch "$HOME/.codex/skills/pragmatic-orchestration/scripts/porch"`。同一客户端存在多个版本时，可使用 `PORCH_BIN_CODEX`、`PORCH_BIN_AGY` 或 `PORCH_BIN_GROK` 指定可执行文件。若 Codex 报告 `agents.enabled` 配置不兼容，应核对 Porch 实际调用的 CLI 版本。

## 使用

在克隆后的仓库根目录运行。

```bash
python3 skills/porch-model-workflow/scripts/run_workflow.py \
  --workdir /path/to/project \
  --test 'python3 -m unittest' \
  -- '为导出接口补充空结果处理，保持非空响应格式。'
```

| 参数 | 用途 |
| --- | --- |
| `--task-file` | 从文件读取需求，可替代命令末尾的任务正文。 |
| `--confirm-plan` | 审核通过后展示方案和审核意见，等待人工确认再实施。 |
| `--profiles` | 读取本次运行的阶段配置，按需指定客户端、模型和推理档位。 |
| `--test` | 指定本地验证命令，可重复传入。包含多条命令的验证过程可封装为测试脚本。 |
| `--timeout` | 设置单个阶段或验证命令的超时，默认 600 秒。 |

在 Codex 中使用时，从仓库根目录安装 Skill。安装后开启新的 Codex 会话。

```bash
mkdir -p "$HOME/.codex/skills"
test ! -e "$HOME/.codex/skills/porch-model-workflow" && \
  cp -R skills/porch-model-workflow "$HOME/.codex/skills/"
```

对话示例为“用 Porch 三阶段工作流处理这个需求，工作目录是当前项目，实施后运行 `python3 -m unittest`”。[Skill 入口](skills/porch-model-workflow/SKILL.md)

已安装旧版 Skill 时，将仓库中的新版 `agents.json` 和 `SKILL.md` 同步到本地 Skill 目录，再开启新的 Codex 会话。

## 自定义模型配置

默认配置位于 [`agents.json`](skills/porch-model-workflow/agents.json)。可在本地创建 `workflow-profiles.json`，通过 `--profiles` 传入。`agents` 下的 `plan`、`review` 和 `execute` 对应三个阶段。配置按字段覆盖，省略的阶段或字段继承默认值。

以下配置将本次规划切换为 GPT-6.2 Sol High。审核和实施沿用各自的默认配置。

```json
{
  "agents": {
    "plan": {
      "model": "gpt-6.2-sol",
      "effort": "high"
    }
  }
}
```

```bash
python3 skills/porch-model-workflow/scripts/run_workflow.py \
  --workdir /path/to/project \
  --profiles workflow-profiles.json \
  --task-file /path/to/task.md
```

`backend` 支持 `codex-cli`、`antigravity-cli` 和 `grok-build`。更换客户端时须同时指定其模型 ID。`effort` 填写目标模型支持的推理档位。Antigravity 的模型 ID 已包含档位时，可将 `effort` 设为空字符串，由 CLI 按该模型 ID 运行。自定义配置调整各阶段的承担方，工作流仍依次完成规划、审核与实施。

## 输出约定

| 文件 | 用途 |
| --- | --- |
| `plan.md` | 规划方案 |
| `review.md` | 审核结论与理由 |
| `execute.stdout` | 实施阶段输出 |
| `test-*.stdout`、`test-*.stderr` | 本地测试日志 |
| `profiles.json` | 本次运行应用的完整阶段配置 |
| `run.json` | 运行状态和已通过阶段 |

运行器在终端输出本地记录目录。三阶段与全部已指定的验证命令通过时，状态为 `passed`。未指定验证命令且实施成功时，状态为 `completed_without_tests`。阶段调用失败、审核阻断或验证命令失败均记为 `failed`。

实施阶段通过 Porch 的 `delegate` 模式直接修改 `--workdir` 指向的项目。执行或验证失败后，可依据运行日志与工作目录差异确认已产生的改动。

## 目录结构

```text
skills/porch-model-workflow/
├── SKILL.md                  # Agent 调用入口
├── agents.json               # 三个阶段的模型和推理档位
└── scripts/run_workflow.py    # 审核门槛、执行与本地测试
```
