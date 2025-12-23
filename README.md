# Subtitle Styler 🎬

一个轻量级、现代化的 Web 端字幕样式编辑器。
专为视频创作者设计，支持将 **SRT** 字幕文件转换为带有专业样式的 **ASS** 字幕文件，并提供实时所见即所得的预览。

<img src="screenshot.png" width="800" />

> 🛠 **核心功能**：SRT 导入 -> 样式调整 (所见即所得) -> 导出 ASS -> 压制/播放

## ✨ 特性 (Features)

*   **实时预览**：无需反复导出，在 Web 端直接查看字幕渲染效果（支持字号、颜色、描边）。
*   **一键预设**：内置“经典电影”、“综艺特效”、“极简黑白”等多种专业字幕风格，一键美化。
*   **多场景适配**：支持切换 1080P 横屏、抖音/TikTok 竖屏、小红书等多种分辨率画布，自动调整背景图。
*   **无损转换**：基于 `pysubs2` 强大的解析库，完美保留 SRT 时间轴，输出标准的 ASS 格式。
*   **交互友好**：
    *   支持拖拽上传。
    *   支持双击空白处上传。
    *   **无限撤回/重做 (Undo/Redo)**，不怕手滑。
    *   点击字幕列表直接修改文本内容。
*   **本地隐私**：所有处理均在本地运行，文件不上传至云端服务器，安全无忧。

## 🚀 快速开始 (Quick Start)

本项目使用 Python (FastAPI) 构建。建议使用 Conda 管理环境。

### 1. 环境准备

确保你已安装 `conda` 或 `python 3.10+`。

```bash
# 1. 克隆项目
git clone https://github.com/ZionPi/subtitle-styler.git
cd subtitle-styler

# 2. 创建并激活环境 (推荐)
conda create -n subtitle python=3.10
conda activate subtitle

# 3. 安装依赖
make install
# 或者手动运行: pip install -r requirements.txt
```

### 2. 运行服务

```bash
make run
```

### 3. 使用

打开浏览器访问：[http://localhost:8000](http://localhost:8000)

1.  **导入**：将 `.srt` 文件拖入左侧列表。
2.  **编辑**：
    *   在中间面板调整字体、颜色、粗细。
    *   点击“快速预设”体验一键换肤。
    *   在右侧预览区查看效果。
3.  **导出**：点击右上角“导出 ASS”，将生成的 `.ass` 文件与视频放在同一目录下（或导入剪辑软件）即可。

## 🛠 技术栈

*   **Backend**: Python, FastAPI, Pysubs2
*   **Frontend**: Native HTML5, CSS3, JavaScript (No framework required)
*   **Template**: Jinja2

## 📝 常见问题

请参考 [FAQ.md](FAQ.md)

## 🤝 贡献

欢迎提交 Issue 或 Pull Request。

## 📄 License

[MIT License](LICENSE) © 2025

