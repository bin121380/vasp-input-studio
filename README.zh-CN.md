# VASP Input Studio

**把 CIF 或 POSCAR 转成可以逐项检查的 VASP 输入文件。** 在本地浏览器中旋转晶胞、比较 k 点网格、核对 `INCAR`，再把输入文件打包带到计算节点。准备输入时无需安装 VASP。

[English](README.md) · [交互演示](#交互演示) · [快速开始](#快速开始) · [输入文件指南](docs/INPUT_GUIDE.md) · [安装排查](INSTALLATION_TROUBLESHOOTING.md)

[![CI](https://github.com/bin121380/vasp-input-studio/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/bin121380/vasp-input-studio/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-32638e)](requirements.txt)
[![MIT](https://img.shields.io/badge/license-MIT-087b68)](LICENSE)

![SrTiO₃ 工作台。左侧为晶胞，右侧为 INCAR.scf，下方可下载 ZIP](docs/assets/workbench.png)

## 交互演示

打开 [单文件演示](docs/preview.html)，在 GitHub 文件页点击右上角 **Download raw file**，然后用浏览器打开下载的 `preview.html`。演示包含三种结构、每种结构四组预生成的输入文件，可以离线使用。

1. 选 **MoS₂**，打开 **KPOINTS.scf**。
2. 把 **Starting settings** 从 **Quick** 切到 **High**，k 点网格会从 `6 6 1` 变为 `13 13 1`。这个示例沿 **c** 方向留有真空，因此该方向始终只取一个点。
3. 切到 **INCAR.scf** 查看对应的截断能，再点 **Download ZIP**，即可拿到当前这组 16 份输入文件及清单。

演示只展示预先生成的输入。导入自己的结构、修改参数并重新生成文件，需要运行下面的本地应用。

## 快速开始

准备 Python 3.10 或更新版本。首次安装需下载依赖，无需 npm、AiiDA 或 VASP 可执行程序。

**Linux 或 macOS**

```bash
git clone https://github.com/bin121380/vasp-input-studio.git
cd vasp-input-studio
./install.sh
./start.sh
```

**Windows PowerShell** 适用于导入结构、生成和检查输入文件。

```powershell
git clone https://github.com/bin121380/vasp-input-studio.git
Set-Location vasp-input-studio
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8010
```

打开 [127.0.0.1:8010](http://127.0.0.1:8010)，选择 **SrTiO₃** 或 **Import POSCAR or CIF**。已有项目时，从侧栏选择 **Examples** 或 **+ New project**。示例会创建独立项目，遇到重名自动加后缀，创建后不会提交计算。

![首次打开时可选择钙钛矿 SrTiO₃、金刚石结构 Si 原胞或单层 MoS₂](docs/assets/examples.png)

## 如何核对输入

| 你关心的问题 | 操作 |
| --- | --- |
| 原子数和结构是否符合预期 | 在 **Overview** 旋转、缩放晶胞。边界镜像和扩胞仅用于显示，图例按原始 POSCAR 统计。 |
| k 点网格和截断能怎么选 | 在 **Setup** 检查维度、真空方向和磁性提示。选择精度档位，核对网格与截断能后点击 **Save Parameters**。 |
| 怎么把输入带到集群 | 在 **Overview** 查看单个文件，或下载 ZIP。`manifest.json` 记录文件校验值、缺失项、手动修改和过期状态。 |
| 弛豫后用哪份结构 | 压缩包保存原始 POSCAR。后续步骤如果使用了 `runs/relax/CONTCAR`，请单独检查并转移弛豫后的结构。 |
| 能否提交和分析计算 | 配置本地 POSIX 运行环境或 AiiDA 后可跟踪弛豫、自洽、态密度、能带、弹性、电荷、声子和收敛性流程，并查看已有结果。 |

**运行前请自行验证收敛性。** Quick、Standard、High 都只是初始建议。ZIP 中的文件带步骤后缀，实际计算前需选择正确的文件并按 VASP 约定命名，自备与元素顺序一致的授权 POTCAR。压缩包不含 POTCAR、计算输出和本机配置。详见[分步使用说明](docs/INPUT_GUIDE.md)。

## 运行环境与数据

- **仅准备输入**时使用 [requirements.txt](requirements.txt) 即可。CIF 导入使用 ASE，未配置 VASPKIT 时可用 SeeK-path 生成能带路径。
- **本地提交**需要自行配置 VASP、MPI 和[环境脚本](resources/examples/vasp_env.example.sh)。按具体任务另配 VASPKIT、phonopy 或 Bader。
- **AiiDA** 需要额外安装 [requirements-aiida.txt](requirements-aiida.txt)，配置 profile、daemon、codes 和 POTCAR family。

[配置与存储路径](docs/CONFIGURATION.md)中提供了手动安装和 SSH 隧道示例。应用没有内置身份验证，且能运行本机配置的脚本，请保持监听 `127.0.0.1`，不要直接暴露到公网。

## 反馈、引用与许可

项目处于公开测试阶段。欢迎[提交问题](https://github.com/bin121380/vasp-input-studio/issues/new/choose)，附上可公开的最小示例、操作系统、复现步骤和预期结果。如果它帮你省下了一次手工准备输入的时间，欢迎点一个 Star，让更多同行找到它。

[贡献指南](CONTRIBUTING.md) · [软件引用](CITATION.cff) · [SeeK-path 引用说明](https://seekpath.readthedocs.io/en/latest/maindoc.html#how-to-cite) · [安全说明](SECURITY.md)

程序代码采用 [MIT 许可](LICENSE)，字体保留各自许可。本项目为独立开发的非官方工具，与 VASP 开发团队及 VASP Software GmbH 无隶属关系。VASP 商标归其权利人所有。用户需自行取得 VASP 许可、可执行程序及 POTCAR 数据。本仓库不分发这些内容。
