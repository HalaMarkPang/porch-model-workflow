# Porch Model Workflow

Porch Model Workflow 是一个跨客户端协作的 Agent Skill。它通过 Porch 调用本机已登录的 Codex、Antigravity 和 Grok Build，让三个模型依次完成规划、方案审核和代码实施。

## 解决的问题

手工在三个客户端之间切换时，原始需求、实施方案和审核意见容易在交接时丢失。脚本将原需求和上一阶段交付物一起传给下一个客户端，并根据审核结论决定是否启动实施。

## 工作机制

| 顺序 | 角色 | 默认模型 |
| --- | --- | --- |
| 1 | 规划 | GPT-6.2 Sol High |
| 2 | 方案审核 | Gemini 4 Hydrogen High |
| 3 | 实施 | Grok 4.7 High |

GPT 根据需求和项目生成方案。Gemini 拿到原需求和方案后独立审核，明确批准后才由 Grok 在目标目录实施。实施结束后，脚本执行命令行指定的测试；任一测试失败会写入运行状态并返回非零退出码。

## 安装

需要 macOS 或 Linux、Python 3.9+、Porch 及三个本地 CLI。订阅通过各自客户端登录后生效。

| 客户端 | 订阅与登录 | 怎么核对 |
| --- | --- | --- |
| Codex | 使用 ChatGPT Plus 对应的账号运行 `codex login`。[Codex 订阅说明](https://help.openai.com/en/articles/11369540-using-codex-with-your-chatgpt-plan) | `codex login status` 应显示使用 ChatGPT 登录。 |
| Antigravity | 使用 Google AI Plus 对应的账号启动 `agy` 并完成登录。[Antigravity 套餐说明](https://antigravity.google/docs/plans/) | `agy models` 应能看到 `gemini-4-hydrogen-high`。 |
| Grok Build | 使用开通 Grok Build Pro 的账号运行 `grok login --oauth`，在浏览器完成授权。[Grok Build 终端说明](https://docs.grok.com/build/overview) | 实际运行须能调用 `grok-4.7`。若 CLI 提示未登录，重新运行登录命令并确认浏览器授权已返回终端。 |

桌面端和终端端的登录状态可能不同。模型可用性以当前 CLI 登录账号的模型清单和实际调用结果为准。[Antigravity CLI 安装说明](https://antigravity.google/docs/cli/tutorial/) · [Grok Build 安装说明](https://docs.grok.com/build/agents-window/help/getting-started/install)

安装 Porch 核心 Skill 后，回到本仓库根目录执行下面的检查。[Porch 安装说明](https://github.com/CodeAlive-AI/pragmatic-orchestration/tree/main/skills/pragmatic-orchestration#install)

```bash
codex --version
agy --version
grok --version
python3 skills/porch-model-workflow/scripts/run_workflow.py --help
```

如果 `porch` 在 `PATH` 上，运行器会直接找到它。安装在 Codex Skill 目录时，可给下面的命令加上 `--porch "$HOME/.codex/skills/pragmatic-orchestration/scripts/porch"`。Porch 的 `PORCH_BIN_CODEX`、`PORCH_BIN_AGY` 和 `PORCH_BIN_GROK` 可用于指定本机 CLI 路径。Codex 提示 `agents.enabled` 配置不兼容时，请检查 Porch 调用的 Codex 版本。

## 使用

在克隆后的仓库根目录运行。

```bash
python3 skills/porch-model-workflow/scripts/run_workflow.py \
  --workdir /path/to/project \
  --test 'python3 -m unittest' \
  -- '为导出接口补充空结果处理，保持非空响应格式。'
```

- 长需求用 `--task-file /path/to/task.md` 传入。
- 加 `--confirm-plan` 可在 Gemini 审核通过后查看方案并亲自确认。
- `--test` 可重复传入，每条命令直接运行。复杂测试可放进脚本后传入脚本命令。
- `--timeout` 默认每个阶段或测试 600 秒。

在 Codex 中使用时，从仓库根目录安装 Skill。安装后开启新的 Codex 会话。

```bash
mkdir -p "$HOME/.codex/skills"
test ! -e "$HOME/.codex/skills/porch-model-workflow" && \
  cp -R skills/porch-model-workflow "$HOME/.codex/skills/"
```

对话示例为“用 Porch 三阶段工作流处理这个需求，工作目录是当前项目，实施后运行 `python3 -m unittest`”。[Skill 入口](skills/porch-model-workflow/SKILL.md)

## 输出约定

| 文件 | 用途 |
| --- | --- |
| `plan.md` | GPT 提交的方案 |
| `review.md` | Gemini 的审核结论与理由 |
| `execute.stdout` | Grok 的实施结果 |
| `test-*.stdout`、`test-*.stderr` | 本地测试日志 |
| `run.json` | 运行状态和已通过阶段 |

终端会打印本次运行的本地目录。传入的测试全部通过时，状态为 `passed`。未传 `--test` 时，实施成功记为 `completed_without_tests`。

执行阶段使用 Porch 的 `delegate` 模式。Grok 会直接改动 `--workdir` 指向的项目文件，适合在任务专用的 Git 分支或 checkout 中运行。执行或测试失败后，先检查已有改动再决定是否重跑。

## 目录结构

```text
skills/porch-model-workflow/
├── SKILL.md                  # Agent 调用入口
├── agents.json               # 三个阶段的模型和推理档位
└── scripts/run_workflow.py    # 审核门槛、执行与本地测试
```
