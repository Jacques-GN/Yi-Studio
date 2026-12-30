<div align="center">
  <h1>YI Studio</h1>
  <p><strong>本地视频制作工作室：将原始素材制作成经过剪辑、检查并由人工审核的视频。</strong></p>
  <p>
    <a href="README.md">Français</a> · <a href="README.en.md">English</a> · <a href="README.zh-CN.md">简体中文</a> ·
    <a href="README.hi.md">हिन्दी</a> · <a href="README.es.md">Español</a> · <a href="README.ar.md">العربية</a>
  </p>
  <p>
    <img alt="状态：积极开发中" src="https://img.shields.io/badge/status-active%20development-f59e0b?style=flat-square">
    <img alt="平台：Windows 11" src="https://img.shields.io/badge/platform-Windows%2011-0078D4?style=flat-square">
    <img alt="文档：六种语言" src="https://img.shields.io/badge/README-6%20languages-2563EB?style=flat-square">
  </p>
  <p>
    <a href="#installation">开始使用</a> · <a href="docs/ARCHITECTURE.md">架构</a> ·
    <a href="docs/ETAT_ET_ROADMAP.md">状态与路线图</a> · <a href="AGENTS.md">贡献指南</a>
  </p>
</div>

> **项目状态：积极开发中。** YI Studio 是面向 Windows 11 的本地制作工具，不是 SaaS 服务。当前优先目标是竖屏 9:16 Shorts，同时支持 16:9。部分组件已可用，其他组件仍处于候选或待开发状态；本文会明确区分这些状态。

## 项目简介

YI Studio 帮助创作者将原始视频素材转化为可审阅的成片：转录和粗剪、剪辑方案、字幕与视觉元素、渲染、质量检查以及人工审核。编辑和创意决策由创作者掌控。最终导出和任何发布都必须经过创作者批准。

仓库包含两个相互配合的部分：

- **工作流套件**（`skills/`、`agents/`）：覆盖制作阶段的流程和角色。
- **`yi` 工作室**（`bin/yi`、`yi/`）：本地命令、数据契约、剪辑、渲染、审阅和检查。

它目前还不是云平台、通用视频编辑器或自动发布系统。近期目标是为短视频提供可复现、可验证的本地工作流。

## 仓库提供的功能

| 组件 | 用途 | 文档记录的状态 |
|---|---|---|
| `skills/` 和 `agents/` 工作流 | 启动项目、写作、粗剪、剪辑、包装、准备缩略图、收尾和分发 | 套件已存在；各工作流有各自的范围 |
| `yi` 命令 | 安装并验证工具、检查视频项目、分析素材、组装并检查剪辑 | 在 `bin/yi` 和 `yi/` 中实现 |
| 项目契约 | 通过可版本控制的文件记录项目状态、人工决策、转录、场景和制作选择 | 见 [`docs/CONTRAT.md`](docs/CONTRAT.md) |
| 渲染与运行时 | 根据需求合成场景并生成视频 | Motion DOM 和 FFmpeg 可用且已测试；Remotion 与 HyperFrames 仍是候选 |
| 本地审阅界面 | 在浏览器中预览版本并提交带时间码的反馈 | `yi regie`，服务绑定 `127.0.0.1` |
| API 编排器 | 通过明确配置，为部分代理任务使用免费或付费模型 | 可选；通过环境变量配置 |

### 制作流程

```mermaid
flowchart TB
    A["视频素材"] --> B["转录<br/>与粗剪"]
    B --> C["场景<br/>与编辑决策"]
    C --> D["剪辑<br/>与渲染"]
    D --> E["检查<br/>与审阅"]
    E --> F["批准后导出<br/>9:16 / 16:9"]
```

1. **准备项目。** `yi` 读取并更新视频项目状态。
2. **分析素材。** 本地 whisper.cpp 转录和粗剪工具帮助定位词句及待审片段；编辑决策保持可追溯。
3. **描述剪辑。** `scenes.json` 保存场景和元素；`etat.json` 与 `reponses/` 中的决策卡记录人工决定。
4. **组装并渲染。** 组装器准备轨道和元素。运行时选择器根据场景需求及实际可用、已测试的引擎进行选择；不能用降级回退来掩盖引擎缺失。
5. **检查与审阅。** 技术检查测量输出；审阅界面支持按时间码反馈。自动检查不能替代创意审批。
6. **导出。** 工作流可生成 9:16 和 16:9 格式。交付或发布前仍须获得人工批准。

### 契约与视频项目结构

工作目录遵循有版本的契约，而不是随意拼凑文件：

- `projet.json` 描述项目。
- `etat.json` 和 `reponses/` 跟踪阶段及决策卡/回复。
- `mots.json` 可保存逐词转录。
- `scenes.json` 描述剪辑方案、时间、格式、声音和元素。
- `realisation.json` 可保存相关制作选择。
- 各阶段和版本保留其输出，以便恢复工作和审阅。

详细结构与规则见 [`docs/CONTRAT.md`](docs/CONTRAT.md)。

## 质量检查与人工审阅

项目将可测量的检查与创意判断分开：

- **技术：** 文件是否存在及其属性、格式、编码、尺寸、帧率、时长和媒体轨道。
- **音频：** 同步、响度、峰值、削波和音频截断。
- **画面：** 黑帧、冻结、闪烁、元素溢出、可读性和安全区域。
- **创意：** 节奏、连贯性、对参考风格的忠实度以及选择是否恰当；这些需要人工审阅。

本地审阅界面整合了播放器、转录和带时间码的反馈。创作者可以批准版本或要求修改，区分针对当前视频和针对风格的反馈，并在提交前确认。因此，审阅是工作流中的决策关卡，而不仅是视频播放器。自动检查通过不代表剪辑已获批准。

<a id="installation"></a>
## 安装

**文档支持的平台：** Windows 11 和 PowerShell。前置条件：Python 3.11 或更高版本、Node.js、Git，以及可通过 `PATH` 使用的 `ffmpeg` 和 `ffprobe`。

```powershell
cd C:\TD\Python\Yi-studio
python bin\yi installer
python bin\yi installer --verifier
```

安装程序会准备项目管理的工具。某些运行时或模型可能还需要额外设置；请查看 [`docs/OUTILS.md`](docs/OUTILS.md) 和 [`INSTALLATION.md`](INSTALLATION.md)。安装时间取决于设备和所需模型。

## 快速开始

在仓库根目录中，常用命令包括：

```powershell
python bin\yi creer .\travail\demo --titre "演示" --chaine "my-channel"
python bin\yi etat .\travail\demo
python bin\yi derush analyser .\travail\demo rushes/prise.mp4
python bin\yi monter plan .\travail\demo --format <format-id>
python bin\yi monter valider .\travail\demo
python bin\yi monter assembler .\travail\demo
python bin\yi monter controler .\travail\demo
python bin\yi regie .\travail\demo
```

以上展示了大致顺序，并非无需干预即可运行：某些阶段可能需要文件、决策卡回复或人工批准。`<format-id>` 必须是项目中实际存在的格式；运行 `python bin\yi monter formats` 查看可用格式。`monter controler` 检查审阅条件；`regie` 启动本地服务器并打开审阅页。命令和格式可能变化；调整工作流前请查看 `python bin\yi --help` 和相关契约。

在审阅界面中，创作者可以预览剪辑、浏览转录并为时间码添加反馈。反馈提交前需要确认。服务器设计为本地使用；未评估影响前，不要将其暴露到网络。

### API 编排器（可选）

编排器可单独启动：

```powershell
python yi_agent.py --travail mychannel
```

它支持免费或付费模式，通过项目定义的环境变量配置。以下是在本地 `.env` 文件中的虚构配置示例：

```dotenv
YI_MODE=gratuit
GRATUIT_FOURNISSEUR=openrouter
GRATUIT_MODELE=your-model:free
OPENROUTER_API_KEY=your-key
```

一次只选择一种模式和一个服务商。向外部服务商发出的请求可能会传输完成该请求所需的内容；未经明确授权，不要发送媒体、文本或敏感信息。不要将真实密钥放入仓库。

## 验证与测试

仓库包含 Python 测试和浏览器测试流程。在仓库根目录运行：

```powershell
python -m unittest discover -s tests
node --test tests/test_regie_navigateur.cjs
```

浏览器测试需要相应的浏览器工具和依赖。只有在目标设备上实际运行后，才能声称测试通过；结果可能因已安装的运行时和硬件而异。

检查运行时：

```powershell
python bin\yi runtime etat
python bin\yi runtime choisir --besoins module_dom,sous_titres_mots
```

## 状态、限制与路线图

- **仓库中已有：** 工作流套件、Python `yi` 命令、视频项目契约、转录/粗剪、组装、检查和本地审阅界面。
- **渲染：** 工作室的 Motion DOM 引擎和 FFmpeg 可用且已测试。Remotion 与 HyperFrames 的演示套件已完成渲染，但尚未接入运行时选择器，也未在其他设备上验证。
- **重要限制：** 真实制作流程尚未证明所有高级动效能力（动画界面、插入画面和复杂合成）。仅有字幕并不能证明具备这一制作水平。
- **待开发或验证：** 愿景和路线图中的多项能力仍待实现或证明，包括图像/信息搜集适配器，以及包含高级动效的真实制作流程。

在项目文档中，**已检测**表示发现了某个工具，**可用**表示该工具可在当前设备调用，**已测试**表示运行过具体用例，**可投入使用**表示其质量和稳定性满足目标场景。发现某个工具并不能证明它已达到后续状态。

当前状态和优先级会持续变化，请查看 [`docs/ETAT_ET_ROADMAP.md`](docs/ETAT_ET_ROADMAP.md)、[`docs/VISION.md`](docs/VISION.md) 和 [`docs/REGISTRE_CAPACITES.md`](docs/REGISTRE_CAPACITES.md)。

## 隐私与制作原则

- **本地优先：** 目标是在本地设备处理媒体。外部集成或请求并不自动意味着没有风险。
- **传输前取得同意：** 向外部服务发送媒体、个人数据或项目内容前，先获得明确授权，并核实服务商的费用和政策。
- **密钥管理：** 将密钥保存在被 Git 忽略的本地 `.env` 文件中；使用不含真实值的 `.env.example` 作为模板。
- **人工批准：** 编辑和创意决策、最终导出及任何发布均由创作者控制。
- **来源与许可：** 标注资源来源，并在 [`THIRD_PARTY.md`](THIRD_PARTY.md) 中核实第三方组件许可。

## 仓库目录

```text
bin/yi                 CLI 入口
yi/                    工作室核心：粗剪、剪辑、渲染、审阅、运行时
yi_agent.py            可选 API 编排器
skills/                制作工作流和风格指南
agents/                套件中的专业角色
tests/                 单元测试与浏览器测试
docs/                  愿景、架构、契约、工具、状态和参考资料
cycle_reel/            已版本控制的示例制作流程
```

## 文档与贡献

- [愿景与原则](docs/VISION.md)
- [仓库架构](docs/ARCHITECTURE.md) · [视频项目契约](docs/CONTRAT.md)
- [安装与工具](INSTALLATION.md) · [工具与可移植性](docs/OUTILS.md)
- [当前状态与路线图](docs/ETAT_ET_ROADMAP.md) · [能力登记表](docs/REGISTRE_CAPACITES.md)
- [面向代理和贡献者的说明](AGENTS.md)
- [第三方归属与许可](THIRD_PARTY.md)

修改项目之前，请先阅读 [`AGENTS.md`](AGENTS.md)，再阅读与变更相关的文档。明确区分已验证能力、候选方案和路线图项目；每次变更都应同步更新相关文档和测试。
