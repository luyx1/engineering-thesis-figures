# Engineering Thesis Figures

**工程学术科研插图 Skill · v0.3**

面向工程论文、博士论文和科研项目报告的绘图 Skill。将论文插图的视觉语言、统计表达、工程几何及质量检查转化为可复用规则，配套 Matplotlib 样式和 Python 绘图工具。

A reusable agent skill for publication-oriented engineering figures, with scientific plotting rules, physical-size layouts, geometry utilities and export checks.

## Skill 的形成过程

本项目源于工程科研绘图的实际需求：希望不同类型的插图在保持科学内容真实的基础上，具有一致的学术论文视觉风格。初始视觉参考来自一篇工程类博士论文，而非通用商业图表模板。

1. **参考图分析**：提取论文插图的构图习惯、字体、线宽、配色、点形、统计表达、分面与工程示意关系，按图型整理为可复用设计规范。
2. **Skill 构建**：将设计规则写入 `SKILL.md` 与专项参考文档，配套 Matplotlib 样式、物理尺寸布局、统计与几何工具、实际导出检查。
3. **独立盲测**：此前迭代主要使用 HY4 Flash 免费模型（OpenCode 模型标识：`opencode-go/hy4-flash-free`）进行独立代码生成任务。模型接收规则、任务及必要接口，不提供原论文、原图或内置示例；评估端运行模型代码并查看实际成图。
4. **风格对照与迭代**：将实际成图与参考图的视觉语言比较，针对构图、标注、留白、配色及科学表达的问题修订通用规则，再进行独立任务或自主修正验证。

选择免费模型是为了在较低模型成本下检验规则的可迁移性。生成结果仍受模型的代码能力、空间布局能力及指令遵循能力影响；这不意味着更强的模型一定生成更好的图片。

v0.1 和 v0.2 主要建立绘图规范及技术基础，v0.3 重点进行风格专项迭代。当前维护至第44轮。这里的效果图为独立生成的合成数据或概念示意，不是原论文图像的复制，也不代表真实科研成果。项目不承诺像素级复刻或任意任务首稿通过。

## 效果展示

以下均为 v0.3 独立绘图任务中实际生成、通过阶段验收的最终成图。数据图使用明确的合成数据，工程图为概念示意；不代表实测或真实数值模拟结果。

### 01 参数敏感性分析

宽扁多分面、角色配色、细趋势线与统计区间。

![参数敏感性分析](examples/previews/parameter-sensitivity.png)

### 02 模型验证与配对误差

等比例方形坐标、误差带、MAPE 及配对绝对百分误差区域。

![模型验证与配对误差](examples/previews/model-validation.png)

### 03 多方法与多工况比较

趋势曲线、方向级误差矩阵、配对误差降低量与统一视觉编码。

![多工况比较](examples/previews/multi-condition-comparison.png)

### 04 时程及局部放大

完整时程与局部窗口对应，采用同一数据及一致的模型编码。

![时程及局部放大](examples/previews/time-series.png)

### 05 工程机理

以物理界面、尺寸、变量及公式表达冲刷监测机理。

![工程机理](examples/previews/mechanism-schematic.png)

## 不同模型的同条件生成对照

前期迭代主要采用 HY4 Flash 免费模型。为检验 Skill 在其他模型上的适用性，进一步对比 OpenCode 中的 `opencode-go/hy4-flash-free` 与 `openai/gpt-6-luna`。每项任务向两模型提供完全相同的专项规则、科学内容及函数接口，不提供参考论文、参考图、内置示例或另一模型的输出，限制工具访问。评估端使用相同 Python 绘图环境运行原样返回的首稿代码，分别评价导出、科学关系与视觉质量。

### 技术路线图首稿

| 项目 | HY4 Flash 免费模型 | GPT-6 Luna |
| --- | --- | --- |
| 本次生成耗时 | 167 s | 62 s |
| 原样执行 | 成功导出 | 函数返回值解包错误 |
| 图幅 | 170 × 190 mm | 170 × 116 mm（诊断预览） |
| 视觉特点 | 分区较完整，框体及留白偏大 | 版面更紧凑，部分节点和箭头关系错误 |
| 科学关系 | 基本正确 | 预测与独立证据关系混淆，部分依赖缺失 |
| 风格验收 | 未通过 | 未通过 |

Luna 的诊断预览由评估端临时适配错误接口并单独渲染，不计作独立导出成功。本次 Luna 生成更快，但未体现稳定的执行或科学表达优势。耗时受服务端状态、模型默认推理配置等因素影响，不代表通用性能或成本排名。两张路线图均未达到最终展示标准，因此不加入上方效果图。单次任务不能概括两个模型的总体能力。

## 功能

- 科研视觉规范：字体、配色、线宽、标记、图例、面板比例及图注。
- 数据表达：时程、模型验证、配对误差、敏感性及热图。
- 工程表达：几何投影、尺寸标注、局部视图及技术路线。
- 专业软件后处理：模型与网格、流场、云图的视角、材质及色标规范；保留真实求解数据。
- 质量检查：字体覆盖、画布边界、标注冲突、物理尺寸及导出门禁。
- 输出：PNG、PDF、SVG，支持固定图幅与可编辑矢量结果。

## 安装

将本仓库复制到支持 `SKILL.md` 的 Agent Skills 目录。例如，使用通用用户级 Skills 目录：

```bash
mkdir -p ~/.agents/skills
git clone https://github.com/luyx1/engineering-thesis-figures.git ~/.agents/skills/engineering-thesis-figures
```

不同 Agent 的技能目录和加载方式可能不同，请按相应客户端配置。Skill 本身不要求连接某个特定模型。

### Python 环境

建议使用独立环境。发布版本在 Linux / Python 3.12.3 / NumPy 2.5.4 / Matplotlib 3.11.2 下验证；其他组合尚未全面测试。

```bash
cd ~/.agents/skills/engineering-thesis-figures
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

中文图建议安装 Noto Serif CJK SC 或 Source Han Serif SC；西文可使用 Liberation Serif、DejaVu Serif，系统已有合法授权的 Times New Roman 时也可选用。仓库不分发字体文件。

## 使用方式

在支持 Skills 的 Agent 中提出绘图任务，并提供真实数据、变量、单位、工况和统计定义，例如：

> 使用 engineering-thesis-figures Skill，将所给数据绘制为两列参数敏感性组图，通栏宽度170 mm，保留真实样本统计区间，输出 PNG、PDF、SVG 及可复现源代码。

也可直接运行内置示例：

```bash
python examples/gallery.py --out output --formats png,pdf,svg --dpi 300
```

仅生成一个示例：

```bash
python examples/gallery.py --out output --only parameter_sensitivity --formats png,pdf,svg
```

内置 gallery 含八个可运行的合成或概念示例。上面的五张效果图来自独立风格验收任务，并非 gallery 的逐张输出；其临时盲测脚本未保留，因此不声称能够通过 gallery 精确复现这些图片。

### 直接调用绘图工具

```python
import sys
sys.path.insert(0, "scripts")

import numpy as np
import matplotlib
matplotlib.use("Agg")
from figurekit import setup_style, make_figure, paper_axes, export_figure

setup_style()
fig = make_figure(width_mm=85, height_mm=65)
ax = fig.add_subplot(111)
x = np.linspace(0, 4, 101)
ax.plot(x, np.sin(x), color="#2878B5", lw=1.0)
ax.set(xlabel="Time (s)", ylabel="Response (a.u.)")
paper_axes(ax)
export_figure(fig, "output/response.png", dpi=300)
```

实际科研数据的统计、物理及标注检查须根据任务另行完成，不应仅依赖示例或默认设置。

## 目录结构

```text
engineering-thesis-figures/
├── SKILL.md
├── assets/
│   └── engineering-thesis.mplstyle
├── references/
│   ├── figure-selection.md
│   ├── visual-language.md
│   ├── engineering-geometry.md
│   ├── software-visualization.md
│   ├── style-specialties.md
│   └── quality-control.md
├── scripts/
│   └── figurekit.py
├── examples/
│   ├── gallery.py
│   └── previews/
├── requirements.txt
├── LICENSE
└── README.md
```

## 适用边界

v0.3 已完成五类核心图型的代表性风格验收。技术路线图正在重新进行专项视觉迭代，暂不展示其效果图。验收不意味着所有输入均可首稿通过，也不保证像素级复刻。专业软件后处理规范已建立，但尚未通过真实工程文件的渲染复验。自动检查不能代替科学审查与最终视觉审查。

## License

[MIT](LICENSE)。本仓库公开独立编写的 Skill、绘图代码与合成或概念示例，不包含参考论文原文、原图、第三方字体或私有研究数据。第三方依赖遵循各自许可证。
