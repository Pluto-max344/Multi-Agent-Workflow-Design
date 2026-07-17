# 基于 AFLOW 的大语言模型多智能体工作流构建与实验分析

本仓库用于记录课程项目中对 AFLOW（Automating Agentic Workflow Generation）的论文阅读、代码复现、环境配置和实验分析结果。项目主要围绕“大语言模型多智能体系统如何在工程上构建与优化”这一问题展开，重点分析 AFLOW 如何通过 Operator、Workflow、Evaluator 和 Optimizer 将多个大模型调用组织成可执行、可评估、可自动优化的工作流。

## 一、项目内容

本项目主要包括以下几部分内容：

1. 阅读 AFLOW 论文与开源代码，理解其多智能体工作流构建方式；
2. 根据官方 README 完成 AFlow 环境安装与模型接口配置；
3. 在 GSM8K 和 MATH 两个数学推理基准上运行实验；
4. 比较基模直接调用、CoT 提示和 AFLOW 自动工作流优化的结果；
5. 分析 AFLOW 搜索出的最优工作流结构及其性能变化；
6. 整理实验图表和课程报告。

## 二、AFLOW 方法简介

AFLOW 将基于大模型的多智能体系统表示为“可执行 Workflow + 自动优化器”的结构。系统中每个 Operator 可以看作一种智能体能力模块，例如生成答案、审查结果、修改答案、多候选投票、程序化验证等。Workflow 负责组织多个 Operator 的调用顺序，并通过 Python 代码显式表达分支、循环、上下文传递和结果选择。

AFLOW 的优化器基于 Monte Carlo Tree Search（MCTS）思想进行搜索。每个搜索树节点对应一个完整的 Workflow。系统会反复选择已有工作流、调用优化模型修改代码或提示词、在验证集上执行新工作流，并根据得分反馈更新搜索经验。这样，AFLOW 能够从简单的初始工作流逐步搜索出更复杂、更适合任务的多智能体协作结构。

## 三、实验环境

实验环境如下：

* 操作系统：Windows
* Python：3.9
* 环境管理：Conda
* 大模型接口：Kimi Open Platform
* 使用模型：Kimi-K2.5 / Kimi-K2.6
* 主要依赖：openai、numpy、pandas、PyYAML、tqdm、pydantic、requests 等

环境安装命令如下：

```bash
git clone https://github.com/FoundationAgents/AFlow.git
cd AFlow

conda create -n aflow python=3.9
conda activate aflow

python -m pip install -r requirements.txt
python -m pip install requests
```

其中 `requests` 是实际运行过程中补充安装的依赖，因为项目中的 `data/download_data.py` 使用了该库，但当前依赖文件中未完整列出。

## 四、模型配置

AFlow 需要在 `config/config2.yaml` 中配置大模型接口。本实验使用中国大陆 Kimi 开放平台，因此 base_url 设置为：

```text
https://api.moonshot.cn/v1
```

配置示例如下：

```yaml
models:
  kimi-k2.5:
    api_type: "openai"
    base_url: "https://api.moonshot.cn/v1"
    api_key: "请填写自己的 API Key"
    temperature: 1
    top_p: 0.95
```

注意事项：

1. 请勿将真实 API Key 上传到 GitHub；
2. `--opt_model_name` 和 `--exec_model_name` 必须与配置文件中的模型键名一致；
3. 使用国内 Kimi 平台时应使用 `.cn` 接口地址；
4. Kimi-K2 系列模型要求 `temperature=1`，`top_p=0.95`；
5. 若使用其他模型，需要根据对应平台文档修改 `base_url`、模型名和采样参数。

## 五、实验设置

本实验选取两个数学推理基准：

* GSM8K：基础数学文字题推理任务；
* MATH：更高难度的数学推理任务。

比较的方法包括：

1. Direct Prompt：仅使用基模直接回答；
2. CoT Prompt：使用人工设计的 Chain-of-Thought 提示；
3. AFLOW：使用自动工作流搜索得到的最优工作流。

由于 API 调用成本限制，本项目未进一步运行 HumanEval、MBPP、HotpotQA、DROP 等代码生成或问答类 benchmark，因此实验结论主要针对数学推理任务。

## 六、运行命令

GSM8K 实验示例：

```bash
python run.py --dataset GSM8K --max_rounds 2 --validation_rounds 1 --sample 1 --opt_model_name kimi-k2.5 --exec_model_name kimi-k2.5
```

MATH 实验示例：

```bash
python run.py --dataset MATH --max_rounds 5 --validation_rounds 1 --sample 1 --opt_model_name kimi-k2.5 --exec_model_name kimi-k2.5
```

参数说明：

* `--dataset`：指定数据集；
* `--max_rounds`：AFLOW 自动优化轮数；
* `--validation_rounds`：每个候选工作流重复验证次数；
* `--sample`：每轮采样的候选工作流数量；
* `--opt_model_name`：用于修改和生成工作流的优化模型；
* `--exec_model_name`：用于执行工作流并完成任务的模型。

需要注意的是，AFlow 会先评估初始工作流作为 `round 1`，然后再执行 `max_rounds` 次自动优化。因此当 `max_rounds=2` 时，通常会得到 `round 1`、`round 2` 和 `round 3` 三轮结果。

## 七、实验结果

实验结果如下：

| Benchmark | Direct Prompt | CoT Prompt | AFLOW Best |
| --------- | ------------: | ---------: | ---------: |
| GSM8K     |        83.33% |     97.73% |     96.97% |
| MATH      |        69.75% |     62.18% |     79.83% |

其中：

* GSM8K 的 AFLOW 最优结果出现在 round 3；
* MATH 的 AFLOW 最优结果出现在 round 5；
* 实验日志中的 `avg_cost` 和 `total_cost` 显示为 0，是因为 AFlow 内置成本统计模块未能正确解析 Kimi 返回的计费信息，不代表实际 API 无消耗。

## 八、结果分析

在 GSM8K 上，Direct Prompt 得分为 83.33%，CoT Prompt 提升到 97.73%，AFLOW 最优结果为 96.97%。这说明对于较结构化的数学文字题，人工设计的逐步推理提示已经能够显著提升模型表现。AFLOW 搜索出的 GSM8K 最优工作流也较为简洁，主要包含“解题”和“最终答案抽取”两个阶段。

在 MATH 上，Direct Prompt 得分为 69.75%，CoT Prompt 下降到 62.18%，而 AFLOW 最优结果达到 79.83%。这一结果说明，在更复杂的数学推理任务中，简单增加固定的 CoT 提示并不一定带来提升，反而可能引入冗余推理、格式错误或额外干扰。AFLOW 搜索得到的最优 MATH 工作流包含多次候选解生成、自一致性集成、程序化验证和最终复核，体现了多智能体协作结构在复杂任务中的优势。

同时，AFLOW 的搜索过程并非单调提升。例如部分 round 得分为 0 或出现明显回落，说明自动生成的候选工作流可能失败或退化。因此，实际使用 AFLOW 时应保存历史结果，并选择验证集上表现最好的 workflow，而不是简单采用最后一轮结果。

## 九、仓库结构说明

建议仓库结构如下：

```text
.
├── README.txt
├── report/
│   └── AFLOW_实验报告_完整.docx
├── figures/
│   ├── benchmark_comparison_bar_chart.png
│   ├── gsm8k_aflow_search_curve.png
│   ├── math_aflow_search_curve.png
│   └── aflow_system_structure.png
├── results/
│   ├── GSM8K_aflow_results.json
│   ├── GSM8K_cot_results.json
│   ├── MATH_aflow_results.json
│   ├── MATH_cot_results.json
│   ├── GSM8K_best_result.csv
│   └── MATH_best_result.csv
└── workflows/
    ├── GSM8K_round3_graph.py
    ├── GSM8K_round3_prompt.py
    ├── MATH_round5_graph.py
    └── MATH_round5_prompt.py
```

其中：

* `report/` 保存课程报告；
* `figures/` 保存实验图；
* `results/` 保存实验结果文件；
* `workflows/` 保存 AFLOW 搜索得到的代表性工作流代码。

## 十、注意事项

1. 本仓库仅保存实验结果和分析材料，不包含真实 API Key；
2. 若需要复现实验，请先按 AFlow 官方 README 安装原始项目；
3. 本实验结果受模型版本、API 参数、验证集划分和随机性影响，可能与重新运行结果略有差异；
4. 由于经费限制，本实验只在 GSM8K 和 MATH 两个数学推理任务上运行，未覆盖代码生成和开放问答任务；
5. 本项目主要用于课程学习和实验分析，不作为严格的论文复现实验结论。

## 十一、参考资料

1. Jiayi Zhang et al. AFLOW: Automating Agentic Workflow Generation. ICLR 2025.
2. AFlow GitHub Repository: https://github.com/FoundationAgents/AFlow
3. Kimi Open Platform: https://platform.kimi.com/
