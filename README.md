# Engineering Thesis Figures

**工程学术科研插图 Skill · v0.3**

面向工程论文、博士论文和科研项目报告的绘图 Skill。将论文插图的视觉语言、统计表达、工程几何及质量检查转化为可复用规则，配套 Matplotlib 样式和 Python 绘图工具。

A reusable agent skill for publication-oriented engineering figures, with scientific plotting rules, physical-size layouts, geometry utilities and export checks.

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

### 05 技术路线

阶段分区、紧凑节点与明确的研究依赖关系。

![技术路线](examples/previews/research-workflow.png)

### 06 工程机理

以物理界面、尺寸、变量及公式表达冲刷监测机理。

![工程机理](examples/previews/mechanism-schematic.png)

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

内置 gallery 含八个可运行的合成或概念示例。上面的六张效果图来自独立风格验收任务，并非 gallery 的逐张输出；其临时盲测脚本未保留，因此不声称能够通过 gallery 精确复现这些图片。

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

v0.3 已完成六类核心图型的代表性独立任务及自主修正验收。验收不意味着所有输入均可首稿通过，也不保证像素级复刻。专业软件后处理规范已建立，但尚未通过真实工程文件的渲染复验。自动检查不能代替科学审查与最终视觉审查。

## License

[MIT](LICENSE)。本仓库公开独立编写的 Skill、绘图代码与合成或概念示例，不包含参考论文原文、原图、第三方字体或私有研究数据。第三方依赖遵循各自许可证。
