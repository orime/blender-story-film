# Blender Story Film · Python + Blender 叙事短片技能

把一首古诗、一段故事或一份分镜，做成真正由 Blender 渲染的 3D 短片。仓库提供可执行工具和《江雪》低多边形示例；新题材由你的 Agent 设计分镜并编写对应的场景，不是换个标题就复用同一套画面。

**可以交付：** 可编辑的 Blender 工程、逐镜时间轴、SRT、H.264 High / 8-bit 4:2:0 MP4。支持导入现成旁白或歌曲；试跑不需要账号、API Key 或外部素材。

## 作品演示

<table>
<tr>
<td align="center"><strong>《江雪》</strong></td>
<td align="center"><strong>《茅屋为秋风所破歌》</strong></td>
</tr>
<tr>
<td><a href="https://github.com/orime/blender-story-film/releases/download/film-demos/jiangxue.mp4"><img src="https://github.com/orime/blender-story-film/releases/download/film-demos/jiangxue-preview.gif" width="384" alt="《江雪》动图预览：风雪里一叶渔舟"></a></td>
<td><a href="https://github.com/orime/blender-story-film/releases/download/film-demos/maowu-1080p.mp4"><img src="https://github.com/orime/blender-story-film/releases/download/film-demos/maowu-preview.gif" width="384" alt="《茅屋为秋风所破歌》动图预览：屋顶的茅草被秋风掀走"></a></td>
</tr>
<tr>
<td>18 秒 · Blender。<a href="https://github.com/orime/blender-story-film/releases/download/film-demos/jiangxue.mp4">下载完整版 MP4</a> · <a href="https://www.bilibili.com/video/BV1DBCcz7E8F/">B 站观看</a></td>
<td>1 分 26 秒 · 1080P。早期 Python + ModernGL 作品，展示分镜与程序化动画思路，不是本 Skill 的 Blender 直出。<a href="https://github.com/orime/blender-story-film/releases/download/film-demos/maowu-1080p.mp4">下载完整版 MP4</a> · <a href="https://www.bilibili.com/video/BV1HvCFzhEHN/">B 站观看</a></td>
</tr>
</table>

### 《春江花月夜》

<a href="https://github.com/orime/blender-story-film/releases/download/film-demos/chunjiang-576p.mp4"><img src="https://github.com/orime/blender-story-film/releases/download/film-demos/chunjiang-preview.gif" width="384" alt="《春江花月夜》动图预览：花枝掠过镜头，月光映在江面"></a>

2 分 06 秒 · 原生 576P。Python + ModernGL 作品，展示月色倒影、落花和连续运镜。[下载完整版 MP4](https://github.com/orime/blender-story-film/releases/download/film-demos/chunjiang-576p.mp4) · [B 站观看](https://www.bilibili.com/video/BV1YgCFzmEYo/)

动图和成片都在 [GitHub Releases](https://github.com/orime/blender-story-film/releases/tag/film-demos)，不在 Git 源码目录。安装只克隆技能代码和小型可运行示例，不会下载视频。

## 安装

把整个仓库克隆到 Agent 能发现的技能目录，必须保留 SKILL.md 与脚本的相对位置。以下是 Codex 的用户级安装：

macOS / Linux：

    mkdir -p ~/.agents/skills
    git clone https://github.com/orime/blender-story-film.git ~/.agents/skills/blender-story-film

Windows PowerShell：

    $skills = Join-Path $HOME '.agents\skills'
    New-Item -ItemType Directory -Force $skills | Out-Null
    git clone https://github.com/orime/blender-story-film.git (Join-Path $skills 'blender-story-film')

然后向 Agent 说：**“用 blender-story-film 把《江雪》做成 1080P 3D 短片，交付 .blend、分镜、字幕和 MP4。”** 新窗口没看到技能时，重启会话。其他支持 Agent Skills 的工具，请克隆到该工具指定的技能目录，或让 Agent 直接读取 SKILL.md。

## 不靠 Agent 也能运行

要求：Blender 4.5 LTS（EEVEE 需要支持的显卡；无显卡用 Cycles CPU）、Python 3.10+、FFmpeg（含 libx264）。把可执行文件加入 PATH，或传入完整路径。FFprobe 用来做可选的编码检查。

在仓库根目录运行：

    python scripts/run.py examples/jiangxue.json --out build/jiangxue-preview --preview

完整 1080P：

    python scripts/run.py examples/jiangxue.json --out build/jiangxue

带已对齐的音频：

    python scripts/run.py my-story.json --out build/my-story --audio voice.wav --subtitles soft

输出目录需是新建或空目录。示例默认静音；`--subtitles soft` 封装可切换的字幕，并另存 SRT；`--subtitles burn` 烧字幕需 FFmpeg 带 libass、机器安装支持字幕语言的字体。诗句有长短变化时先锁定音频和时间码，不应直接拿行数平均分配。

如果软件未加入 PATH，用 `--blender`、`--ffmpeg` 参数指定可执行文件。例如 Windows 下将 `--blender "C:/Program Files/Blender Foundation/Blender 4.5/blender.exe"` 加到命令末尾。使用 `--engine cycles` 可在不具备 EEVEE 所需设备时改用 CPU，建议先跑低清预览。

新题材、自定义场景、分镜字段见 [工作流](references/workflow.md)。源码许可见 [LICENSE](LICENSE)。示例《江雪》为公版古诗，几何、美术不需要下载素材。生成结果的授权仍取决于你后来引入的字体、音频、模型、图片等素材。
