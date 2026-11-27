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

## 不同模型的实际成图对照

主要迭代模型为 HY4 Flash 免费模型（`opencode-go/hy4-flash-free`），另使用 OpenCode 中的 `openai/gpt-6-luna` 进行同任务成图比较。

比较以完整、科学内容一致的实际成图为依据：相同原始数据或研究关系、相同图型规则与绘图环境，分别完成绘图、必要的自主修正或明确披露的评估端修正后，再观察论文风格、空间利用、线型配色、字体及标注层级。函数接口错误、执行失败及诊断预览不作为视觉质量对照图片。不同模型允许完成必要的修正；本节不作为首稿成功率、推理速度或模型总体能力的基准测试。

### 时程及局部放大图

同一合成水位时程、同一选窗、170 mm 图宽及 200 dpi。左为 HY4 Flash 免费模型，右为 GPT-6 Luna。两张图均为实际导出图片，原始信号及两个局部窗口经独立核验一致。

![HY4 Flash Free 与 GPT-6 Luna 时程成图对照](examples/model-comparison/time-side-by-side.png)

| 视觉项目 | HY4 Flash Free | GPT-6 Luna |
| --- | --- | --- |
| 主辅绘图区宽度比 | 2.22:1 | 2.25:1 |
| 局部图相对高度 | 82% | 100% |
| 图幅 | 170 × 143 mm | 170 × 135 mm |
| 选窗 | 完整红色虚线框 | 两侧红色虚线 |
| 分面短题 | 主图下方 | 整行居中 |

两者的配色、字体和线型总体接近。HY4 更符合本 Skill 的主辅高度层级与选窗表达；Luna 的整行题注更对称。Luna 经自主修正后，由评估端仅将列间距从 7 mm 调整至 20 mm，保留其原数据、字体、配色、线型和面板高度，并通过原导出检查。HY4 使用此次任务的原样首稿。此对照展示最终视觉差异，不构成两种模型总体能力或自主成功率的排名。

原尺寸图片：[HY4](examples/model-comparison/hy4-time.png) · [Luna](examples/model-comparison/luna-time.png)。

### 多因素参数敏感性图

相同六个因素、四个角色及每组8次重复样本。实际均值曲线和样本标准差色带已逐面板核验。

![HY4 与 Luna 参数敏感性图](examples/model-comparison/sensitivity-side-by-side.png)

HY4 使用统一纵轴范围和更明确的分面下置层级；Luna 使用各分面独立纵轴范围，局部变化更显著。评估端修正 HY4 的重复面板索引，修正 Luna 的中文图例字体、底部空间并补充原导出检查。两者原始样本未变。[HY4 原图](examples/model-comparison/hy4-sensitivity.png) · [Luna 原图](examples/model-comparison/luna-sensitivity.png)。

### 模型验证与配对误差图

共同80个合成水深样本、相同预测数组和5%阈值。MAPE 为5.2%与2.3%；四区实际数量为均达标44、仅A达标4、仅B达标28、均未达标4。

![HY4 与 Luna 模型验证图](examples/model-comparison/validation-side-by-side.png)

HY4 保留下置短题与部分安全的轴内区域计数，Luna 采用上置短题且区域计数另列图外。HY4 原样导出；评估端修正 Luna 的中文字体、误差区填色、计数说明、底注位置及APE显示范围，避免裁切样本。未改变原始数据。[HY4 原图](examples/model-comparison/hy4-validation.png) · [Luna 原图](examples/model-comparison/luna-validation.png)。

### 多方法、多工况对比图

同一组五方法、三个方向、四个流速和每工况8次重复样本。两种图的五方法趋势、3×5方向汇总矩阵和四组96个配对差值均已核验一致。

![HY4 与 Luna 多工况对比图](examples/model-comparison/comparison-side-by-side.png)

HY4 保留轴内角度符号、下置短题和较大的热图；Luna 的右侧数值列独立、说明更精简。评估端修正 HY4 统计数字的坐标变换及速度单位，修正 Luna 的数组索引、矩阵行列、中文字体、图例文字、轴范围及面板间距。原始样本与配对误差未变。[HY4 原图](examples/model-comparison/hy4-comparison.png) · [Luna 原图](examples/model-comparison/luna-comparison.png)。

### 对照范围与限制

目前四类数据图完成双方实际成图对照。工程机理与技术路线图尚未形成双方通过科学关系及视觉审查的成品，不展示失败稿。此次包含评估端修正，不能作为完全自主生成的模型基准。上方五张 Skill 效果图保持原有代表性验收成品，不用比较稿替换。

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
