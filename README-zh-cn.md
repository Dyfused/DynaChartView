<h1 style="margin-top: 0" align="center">DynaChartView</h1>

<h2 style="margin-top: 0" align="center"><strong>中文</strong> | <a href="./README.md">English</a></h2>

<p align="center">Dynamite音乐游戏谱面图片生成工具 (C++ 实现)</p>

---

## 项目结构

下面列出仓库的主要目录与文件（自顶向下）：

```
DynaChartView/
├─ CMakeLists.txt                # 顶层 CMake 构建配置
├─ README.md                     # 项目说明（包含本节）
├─ README-zh-cn.md          # 中文项目说明（包含本节）
├─ ImageGenerator/               # 图像生成子工程（渲染器与资源）
│  ├─ CMakeLists.txt
│  ├─ include/
│  │  └─ dynachart_renderer.h    # 渲染器头文件
│  └─ src/
│     ├─ dynachart_renderer.cpp  # 渲染器实现
│     └─ dynachart_renderer_legacy.cpp  # 旧式渲染器(v1.1.0及以前)实现
├─ src/
│  └─ main.cpp                    # 程序入口、命令行解析与协调逻辑
├─ include/
│  ├─ version.h.in                  # 版本信息模板，CMake 配置时生成 version.h
│  └─ version.h                   # 项目版本常量
├─ ChartStore/                    # 谱面数据结构与解析相关代码
│  └─ include/
│     └─ chart_store.h            # ChartStore 类定义
├─ dynachartview_mcp_server.py      # MCP 服务器脚本
├─ .gitignore
├─ .gitattributes
└─ LICENSE.txt
```

说明：

- `ImageGenerator` 包含实际的 Dynachart 风格渲染实现（基于 OpenCV 与 FreeType）。
- `src/main.cpp` 是命令行工具的入口，负责读取谱面（XML）、初始化渲染器并保存输出图像。
- `ChartStore/include/chart_store.h` 提供谱面数据的内存结构与解析功能。
- 顶层 `CMakeLists.txt` 与子目录 `ImageGenerator/CMakeLists.txt` 用于配置与构建（使用 Ninja 生成器，C++14，MSVC /utf-8 编码）。

---

## 🔭 结果示例

<img width="8344" height="23144" alt="Estahv H11" src="https://github.com/user-attachments/assets/4ce0dfd5-a5b2-4d72-841e-200727a07530" />
Estahv Hard 11 (默认参数)

<img width="16688" height="15224" alt="Finixtahv G15" src="https://github.com/user-attachments/assets/0467d717-ed8f-46d5-889d-72df26b80879" />
Finixtahv Giga 15 (-b 2 -l 15 -S 0.7 —— 每2小节高亮小节线，显示时间戳，一页有15小节，流速0.7)

## 🚀 使用方法

### 命令行工具

#### 基本用法

```bash
# Windows
.\build\Release\DynaChartView.exe input.xml output.png

# Linux/macOS
./build/DynaChartView input.xml output.png
```

#### 命令行参数

```
用法：DynaChartView <输入文件> <输出文件> [选项]

选项:
  -s <float>, --scale <float>        缩放比例 (默认：0.25)
  -S, --speed <float>       显示速度 (决定小节高度，默认：0.5)
  -b, --bar-span <int>      高亮小节线间隔 (默认：2)
  -l, --page-limit <int>    每页小节数 (默认：32)
  -f, --font <path>         字体路径 (默认：系统文件夹的arial.ttf)
  --help                    显示帮助信息
  --legacy-render           使用旧式渲染 (HOLD重叠部分不会叠加而是互相遮挡)
  --use-system-font         使用系统字体 (默认行为)

示例:
  DynaChartView chart.xml
  DynaChartView chart.xml chart.png
  DynaChartView chart.xml chart.png -s 1.2
  DynaChartView chart.xml chart.png -S 0.7 -l 24
  DynaChartView chart.xml chart.png -f /usr/share/fonts/arial.ttf
```

#### 缺少MSVC运行时？

release中提供的.exe安装包，安装后看安装文件夹，里面有vc_redist.x64.exe，运行即可安装MSVC运行时

### C++ API 集成

```cpp
#include "chart_store.h"
#include "dynachart_renderer.h"

int main() {
    // 1. 读取谱面
    chart_store chart;
    int result = chart.readfile("chart.xml");

    if (result != 0) {
        std::cerr << "Failed to load chart: " << result << std::endl;
        return 1;
    }

    // 2. 创建渲染器
    DynachartRenderer renderer;

    // 3. 设置选项
    DynachartRenderer::Options options;
    options.scale = 1.5;
    options.barHeight = 60.0;
    options.gridVisible = true;

    // 4. 生成图片
    renderer.render(chart, "output.png", options);

    return 0;
}
```


## 🤖 MCP（模型上下文协议）集成

DynaChartView 可作为 **MCP 服务器** 运行，让 AI 智能体（如 Claude Desktop、Hermes Agent、Codex 等）通过自然语言对话直接渲染谱面。

### 什么是 MCP？

[模型上下文协议（MCP）](https://modelcontextprotocol.io) 是一个开放标准，用于将 AI 智能体连接到外部工具和数据源。将 DynaChartView 封装为 MCP 服务器后，任何兼容 MCP 的 AI 助手都可以：

- 按需将谱面 XML 渲染为 PNG 图片
- 查看谱面元数据（音符数、BPM 变化等）
- 通过自然语言请求自定义渲染参数

### MCP 服务器设置

MCP 服务器是一个 Python 脚本（`dynachartview_mcp_server.py`），与 `DynaChartView.exe` 放在同一目录下。

#### 前置要求

- Python 3.10 或更高版本
- `fastmcp`（唯一的 Python 依赖）：

```bash
pip install fastmcp
```

- `DynaChartView` 可执行文件（服务器通过调用其 CLI 工作）

#### 运行服务器

```bash
# stdio 模式（默认；由 MCP 客户端启动时使用）
python dynachartview_mcp_server.py

# 可流式 HTTP 模式（端点：http://127.0.0.1:8000/mcp）
python dynachartview_mcp_server.py --transport http

# 旧式 HTTP SSE 模式
python dynachartview_mcp_server.py --transport sse
```

#### 启动脚本

可以使用提供的启动脚本交互式选择传输模式；在 HTTP/SSE 模式下还可以选择监听地址和端口。也支持通过位置参数传入（`模式 [监听地址] [端口]`）：

```bash
# Windows
launch_mcp_server.bat
launch_mcp_server.bat http 0.0.0.0 8080

# Linux / macOS
bash launch_mcp_server.sh
bash launch_mcp_server.sh http 0.0.0.0 8080
```

你可以在 MCP 客户端中配置可执行文件路径（见下文），也可以通过放在脚本同目录（或当前工作目录）下的 `.env` 文件进行配置。使用 `.env` 时，将 `.env.example` 复制为 `.env` 并设置：

```dotenv
DYNA_CHART_VIEW_PATH=path/to/DynaChartView.exe
```

由 MCP 客户端设置的环境变量优先级高于 `.env` 中的值。

#### 可流式 HTTP 模式（Streamable HTTP）

直接启动服务器即可通过 HTTP 暴露 MCP 端点（默认端点：`http://127.0.0.1:8000/mcp`）：

```bash
python dynachartview_mcp_server.py --transport http
```

使用 `--host` 和 `--port` 修改绑定地址和端口：

```bash
python dynachartview_mcp_server.py --transport http --host 0.0.0.0 --port 8000
```

默认绑定地址为 localhost。绑定到 `0.0.0.0` 会将服务器暴露到网络；仅在有此需要并采取适当保护措施时才应这样做。

在 HTTP 模式下，服务器独立于 MCP 客户端运行，因此请在启动服务器的环境中设置 `DYNA_CHART_VIEW_PATH`（或将可执行文件放在脚本同目录下 / `PATH` 中）。

##### Hermes Agent

```yaml
# ~/.hermes/config.yaml (Windows 系统为 C:/Users/<username>/AppData/Local/hermes/config.yaml)
mcp_servers:
  dynachartview:
    url: http://127.0.0.1:8000/mcp
```

也可以通过命令行添加：

```bash
hermes mcp add dynachartview http://127.0.0.1:8000/mcp
```

然后使用 `/reload-mcp` 重新加载 MCP 服务器。

##### Codex

```toml
# ~/.codex/config.toml
[mcp_servers.dynachartview]
url = "http://127.0.0.1:8000/mcp"
```

也可以通过命令行添加：

```bash
codex mcp add dynachartview --url http://127.0.0.1:8000/mcp
```

##### Claude Code

```bash
claude mcp add --transport http dynachartview http://127.0.0.1:8000/mcp
```

或在项目根目录的 `.mcp.json` 中添加：

```json
{
  "mcpServers": {
    "dynachartview": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

> **注意：** Claude Desktop 的自定义连接器（custom connector）由 Anthropic 的云端基础设施发起连接，需要公网可访问的 HTTPS 端点。如需在本机使用本地 HTTP 服务器，请使用 Claude Code、上面的 stdio 配置，或通过隧道转发。

##### OMP

将服务器添加到 `~/.omp/agent/mcp.json`（用户级）或 `.omp/mcp.json`（项目级）：

```json
{
  "mcpServers": {
    "dynachartview": {
      "type": "http",
      "url": "http://127.0.0.1:8000/mcp"
    }
  }
}
```

#### Hermes Agent（stdio）

```yaml
# ~/.hermes/config.yaml (Windows系统的hermes为 C:/Users/<username>/AppData/Local/hermes/config.yaml)
mcp_servers:
  dynachartview:
    command: python
    args:
      - path/to/dynachartview_mcp_server.py
    env:
      DYNA_CHART_VIEW_PATH: path/to/DynaChartView.exe
```

然后重载 MCP：
```
/reload-mcp
```

#### Claude Desktop（stdio）

```json
{
  "mcpServers": {
    "dynachartview": {
      "command": "python",
      "args": ["path/to/dynachartview_mcp_server.py"],
      "env": {
        "DYNA_CHART_VIEW_PATH": "path/to/DynaChartView.exe"
      }
    }
  }
}
```

#### OMP（stdio）

将服务器添加到 `~/.omp/agent/mcp.json`（用户级）或 `.omp/mcp.json`（项目级）：

```json
{
  "mcpServers": {
    "dynachartview": {
      "type": "stdio",
      "command": "python",
      "args": ["path/to/dynachartview_mcp_server.py"],
      "env": {
        "DYNA_CHART_VIEW_PATH": "path/to/DynaChartView.exe"
      }
    }
  }
}
```

### 可用工具

| 工具 | 说明 |
|------|------|
| `render_chart` | 渲染 XML 谱面为 PNG，支持所有 CLI 参数（scale、speed、page-limit、bar-span、font、legacy-render） |
| `get_chart_info` | 解析谱面元数据：每道音符数、TAP/CHAIN/HOLD 统计、BPM 变化次数 |
| `get_executable_info` | 显示 DynaChartView 版本、路径和帮助信息 |
| `list_render_options` | 列出所有渲染参数及其说明与默认值 |

### 交互示例

配置完成后，你可以用自然语言让 AI 助手渲染谱面：

**基础渲染：**
> "把 C:\charts\song.xml 渲染成 PNG"

**自定义参数：**
> "渲染 C:\charts\song.xml，speed 1.2，scale 0.5，每页 24 小节，小节线间隔 4"

**批量预览：**
> "把 C:\charts\ranking\ 下所有 .xml 生成预览图，每页 20 小节，speed 0.8"

**先看信息再渲染：**
> "看看 C:\charts\song.xml 的音符数，然后选合适的参数渲染"

**调整重渲：**
> "重新渲染 C:\charts\song.png，speed 改成 0.7 —— 条太高了"

---
## 📦 发布安装包

本项目在 GitHub Release 中提供多平台可执行文件，各平台文件说明如下：

ubuntu-20.04-amd64.zip - Linux x64 可执行文件（基于 Ubuntu 20.04 编译）

ubuntu-20.04-arm64.zip - Linux ARM64 可执行文件（基于 Ubuntu 20.04 编译）

macos-arm64.zip - macOS ARM64 可执行文件（基于 macOS 14 编译）

windows-x64.zip - Windows x64 可执行文件（使用 MSVC 2022 编译）

windows-arm64.zip - Windows ARM64 可执行文件（使用 MSVC 2022 编译）

windows-x64-static.zip - Windows x64 静态可执行文件（使用 MSVC 2022 编译，无需VC运行时DLL）

windows-arm64-static.zip - Windows ARM64 静态可执行文件（使用 MSVC 2022 编译，无需VC运行时DLL）

DynaChartView_Setup_xxx.exe - Windows 安装包（包含可执行文件和必要的运行时库，安装后会在系统中注册环境变量）

---
## 🛠️ 编译方法

### Windows 端 (MSVC)

#### 前置要求

1. **Visual Studio 2019/2022** (包含 C++ 桌面开发)
2. **CMake 3.15+**
3. **vcpkg** (推荐，用于管理依赖)

#### 使用 vcpkg 安装依赖 (强烈推荐)

**vcpkg 是 Microsoft 开发的 C/C++ 包管理器，可自动解决 OpenCV 和 FreeType 依赖。**

```powershell
# 1. 克隆 vcpkg (在项目目录外或任意位置)
cd C:\
git clone https://github.com/Microsoft/vcpkg.git
cd vcpkg

# 2. 初始化 vcpkg
.\bootstrap-vcpkg.bat

# 3. 安装项目所需依赖
.\vcpkg install opencv4:x64-windows freetype:x64-windows

# 4. 将 vcpkg 集成到 Visual Studio (可选，但推荐)
.\vcpkg integrate install

# 完成后，CMake 会自动找到这些库
```

**vcpkg 安装说明：**

- `opencv4:x64-windows` - 图像处理库 (包含 core, imgcodecs, highgui 等模块)
- `freetype:x64-windows` - 字体渲染库 (用于时间戳和文本显示)

**CMake 配置时指定 vcpkg toolchain：**

```powershell
cd build
cmake .. -DCMAKE_TOOLCHAIN_FILE="<Your vcpkg install path>\vcpkg\scripts\buildsystems\vcpkg.cmake" -DCMAKE_BUILD_TYPE=Release -DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreaded$<$<CONFIG:Debug>:Debug>"
```

**静态链接 MSVC 运行时**

若使用 vcpkg 静态版本的库，需执行以下步骤：

```
# 1. 安装静态依赖（x64/arm64 可选）
# x64 版本
.\vcpkg install opencv4:x64-windows-static freetype:x64-windows-static
# arm64 版本（可选）
.\vcpkg install opencv4:arm64-windows-static freetype:arm64-windows-static

# 2. 将 vcpkg 集成到 Visual Studio (可选，但推荐)
.\vcpkg integrate install

# 3. 配置 CMake（以 x64 为例）
cmake .. -G "Visual Studio 17 2022" -A x64 `  # arm64 架构替换为 -A arm64
  -DCMAKE_TOOLCHAIN_FILE="<你的vcpkg安装路径>\vcpkg\scripts\buildsystems\vcpkg.cmake" `
  -DVCPKG_TARGET_TRIPLET=x64-windows-static ` # arm64 架构替换为 arm64-windows-static
  -DOpenCV_STATIC=ON `
  -DCMAKE_BUILD_TYPE=Release

# 4. 编译
cmake --build . --config Release
```

> 注意：
> 
> 如需静态链接 MSVC 运行时，建议使用 `-DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreaded$<$<CONFIG:Debug>:Debug>"`（自动为 Release 用 `/MT`、Debug 用 `/MTd`），而非直接设置 `-DCMAKE_EXE_LINKER_FLAGS="/MT"`。



#### 手动安装依赖 (不推荐)

**方法 1：OpenCV 官方安装包 + FreeType 手动编译**

```powershell
# 下载 OpenCV 4.x Windows 安装包
# https://github.com/opencv/opencv/releases

# 解压后设置环境变量
$env:OPENCV_DIR = "C:\opencv\build\x64\vc15\lib"
$env:Path += ";C:\opencv\build\x64\vc15\bin"

# 注意：FreeType 需要单独下载源码编译，较麻烦
```

#### 编译步骤

```powershell
# 1. 进入项目目录
cd path/to/DynaChartView

# 2. 创建构建目录
if (Test-Path build) { Remove-Item -Recurse -Force build }
mkdir build
cd build

# 3. 配置项目 (自动检测 MSVC)
cmake .. -DCMAKE_BUILD_TYPE=Release

# 或者指定生成器
# cmake .. -G "Visual Studio 17 2022" -A x64

# 4. 编译
cmake --build . --config Release

# 5. 运行程序
.\Release\DynaChartView.exe input.xml output.png
```

#### 静态链接 MSVC 运行时

如需生成不依赖 VCRedist 的独立可执行文件：

```powershell
cmake .. -DCMAKE_BUILD_TYPE=Release -DCMAKE_MSVC_RUNTIME_LIBRARY="MultiThreaded$<$<CONFIG:Debug>:Debug>"
```

---

### Linux 端

#### 前置要求

```bash
# Ubuntu / Debian / Linux Mint
sudo apt-get update
sudo apt-get install -y \
    build-essential \
    cmake \
    libopencv-dev \
    libfreetype6-dev

# Fedora / Rocky Linux / RHEL
sudo dnf groupinstall "Development Tools"
sudo dnf install -y cmake opencv-devel freetype-devel
```

#### 编译步骤

```bash
# 1. 进入项目目录
cd DynaChartView

# 2. 创建构建目录
mkdir -p build && cd build

# 3. 配置项目
cmake .. -DCMAKE_BUILD_TYPE=Release

# 4. 编译 (使用所有 CPU 核心)
make -j$(nproc)

# 5. 运行程序
./bin/DynaChartView input.xml output.png
```

#### 静态链接 (可选)

如需构建可在所有 Linux 发行版运行的全静态可执行文件（无依赖）：

```bash
cmake .. -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_EXE_LINKER_FLAGS="-static -static-libgcc -static-libstdc++"
make -j$(nproc)
```

> 注意：需确保已安装静态版本的 `opencv-devel` / `libopencv-dev` 库。

---

### macOS 端

#### 前置要求

```bash
# 安装 Homebrew (如果未安装)
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 安装依赖
brew install cmake opencv freetype
```

#### 编译步骤

```bash
# 1. 进入项目目录
cd DynaChartView

# 2. 创建构建目录
mkdir -p build && cd build

# 3. 配置项目
cmake .. -DCMAKE_BUILD_TYPE=Release

# 4. 编译
make -j$(sysctl -n hw.ncpu)

# 5. 运行程序
./DynaChartView input.xml output.png
```

---

# 文件编码

- **XML 编码**: UTF-8
- **输出图片**: PNG (RGBA)

---

## 🔧 常见问题

### Windows 编译问题

**问题 1: cmake 不是可识别的命令**

```powershell
# 解决方法：将 CMake 添加到 PATH
$env:Path += ";C:\Program Files\CMake\bin"
```

**问题 2: 找不到 OpenCV**

```powershell
# 设置 OpenCV 路径
$env:OpenCV_DIR = "C:\opencv\build"
cmake .. -DCMAKE_PREFIX_PATH="C:\opencv\build"
```

**问题 3: 缺少 MSVC 运行时**

```powershell
# 使用静态链接
cmake .. -DCMAKE_EXE_LINKER_FLAGS="/MT"
```

### Linux 编译问题

**问题 1: CMake 版本过低**

```bash
# 安装新版本
wget https://github.com/Kitware/CMake/releases/download/v3.24.0/cmake-3.24.0-linux-x86_64.tar.gz
tar -xzf cmake-3.24.0-linux-x86_64.tar.gz
sudo cp -r cmake-3.24.0-linux-x86_64/* /usr/local/
```

**问题 2: OpenCV 库找不到**

```bash
# 设置 OpenCV 路径
export OpenCV_DIR=/usr/lib/x86_64-linux-gnu/cmake/opencv4
```

### 运行时问题

**问题 1: 字体渲染不显示**

- Windows: 确保字体路径为 `C:\Windows\Fonts\arial.ttf`
- Linux: 确保字体文件存在且可读

**问题 2: 图片生成失败**

- 检查 OpenCV 是否正确安装
- 确认输入 XML 文件格式正确

---

## 📚 技术细节

### 坐标系统

- **BOARD_SIZE**: 149 像素/单位 (正面轨道宽度基准)
- **NOTE_SIZE**: 129 像素/单位 (侧边轨道宽度基准)
- **FRONT_BOARD_RATE**: 正面轨道缩放系数
- **TIME_SIZE**: 2880 像素 (单页时间宽度)

### 颜色定义

```cpp
// 音符颜色（BGRA 格式）
NOTE_COLOR_NORMAL(255, 255, 0, 255)  // 青色
NOTE_COLOR_CHAIN(51, 51, 255, 255)   // 红色
NOTE_COLOR_HOLD_FILL(0, 100, 50, 255)// 绿色
```

### 进度回调支持

```cpp
DynachartRenderer::Options options;
options.progressCallback = [](int current, int total) {
    double percent = (double)current / total * 100;
    printf("Progress: %d/%d (%.1f%%)\n", current, total, percent);
};

renderer.render(chart, "output.png", options);
```

---

## 🤝 贡献指南

1. Fork 项目
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

---

## 📄 许可证

本项目由 [AXIS5](https://github.com/AXIS5hacker)开发，保留所有权利。

---

## 📞 联系方式

- **开发者**: [AXIS5](https://github.com/AXIS5hacker)
- **项目仓库**: DynaChartView
- **问题反馈**: 通过 GitHub Issues

---

## 🙏 鸣谢

本项目参考了以下开源项目：

- **[Dynachart](https://github.com/Errno2048/Dynachart)** by [Errno2048](https://github.com/Errno2048)
  - Python 原版实现，提供了核心算法和渲染逻辑参考
  - 感谢原作者的开源贡献！

---

## 📝 更新日志

### v1.2.0 (2026-04-15)

* 🐛 **拒绝非法输入**。-s, -S, -l ,-b 参数现在会检查输入值是否合法（例如缩放比例必须大于0，每页小节数必须为正整数等）。如果输入不合法，程序会输出错误信息并退出，而不是继续执行导致不可预期的行为。
* 🎨 **修正图层顺序** - 现在的Note图层顺序为：HOLD底层，NOTE中层，CHAIN顶层。这样不会出现CHAIN被其它Note覆盖的情况了。
* 🔄 **可选v1.1.0渲染** - 通过新增--legacy-render选项，用户可以选择使用旧式渲染方式（v1.1.0版本的渲染逻辑），以兼容某些特殊需求或喜欢旧式视觉效果的用户。

### v1.1.4 (2026-04-15)

* 🎨 调低HOLD颜色亮度 - (0, 134, 70)变为(0, 100, 50)，叠HOLD情况下不那么瞎眼了。

### v1.1.3 (2026-04-14)

* 🐛 **修复Linux端编译**。修复了Linux环境下由于编译器支持问题导致的编译失败。现在在Fedora 36下可以正常编译。
* 🔄 **改变Linux端默认使用字体路径** - fontPath = "/usr/share/fonts/dejavu-sans-fonts/DejaVuSans.ttf";

### v1.1.2 (2026-04-14)

* 🐛 **修复HOLD堆放逻辑**。现在，对于叠在一起的HOLD键，后面的HOLD会正确堆放在前一个HOLD的上方，而不是覆盖在一起了。
* 🎨 **HOLD显示变为透明度显示** - 通过加入新的中间层HoldBoard，HOLD键现在通过调整透明度来显示重叠关系，增强视觉效果。
* 📏 **过宽note跨页显示修复** - 超出单页外部分的note现在被会正确截断。

### v1.1.0 (2026-04-14)

* 🎨 **新增左右侧背景色** - 左侧暗绿色、右侧暗紫色，增强视觉区分度
* 📏 **小节线跨页问题修复** - 确保小节线当前页内绘制
* ⏱️ **时间戳渲染优化** - 修复时间戳跨页渲染问题，在正确位置显示
* 🔄 **半小节线逻辑修复** - 半小节线于drawPage函数绘制，通过drawBoard函数复制到整个图片

### v1.0.1 (2026-04-13)

* 🐛 修复无法正确显示汉字的bug。现在对于任何系统环境都能正确显示文件名了。已在中文和日语系统下测试。

### v1.0.0 (2026-04-12)

* ✨ 初始版本发布
* 🎨 支持三侧谱面渲染
* 📐 音符右端点对齐修复
* ⏱️ 时间戳渲染功能
* 🔄 进度条回调支持
* 🐛 修复多个已知问题 

---

**Happy Charting! 🎵**