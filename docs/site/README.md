# 维护 Code to Video 在线展厅

[访问展厅](https://ait-community.github.io/code-to-video/) · [作品清单](films.json) · [页面生成脚本](build.py) · [站点样式](gallery.css) · [交互](gallery.js)

GitHub Pages 从 `main` 的仓库根目录发布静态文件。`.nojekyll` 让 Pages 直接提供这些文件。站点无需安装前端依赖。

## 添加作品

1. 在 `works` 下建立英文目录，将完整提示词放进 `prompt.md` 的第一个 `text` 围栏代码块。详情页直接读取该段供复制。
2. 在 [films.json](films.json) 中参考同类条目填写元数据。`id` 取作品目录相对 `works/` 的路径，`slug` 用小写英文、数字和连字符。首个短片出现在首页首屏。
3. 将横版海报保存为 `media/<slug>.jpg`。短片使用 10 秒有声预览，已有片段用 `clip` 指向仓库相对路径，新增片段放在 `media/<slug>.mp4`。用 `clipStart` 标出片段在正片里的起点。微景填写 `mini: true`，复用 `works/<id>/<slug>.gif`。
4. 短片的 `shots` 记录每段起始时间和说明，`frames` 按相同顺序记录截图秒数。截图名为 `media/<slug>-1.jpg`、`media/<slug>-2.jpg` 等。只存片段和分镜图，完整视频保留已核实的播放链接。
5. 在 `sources` 里写明文件用途与路径，可以用 `#L16-L40` 定位代码行。共用示例要标明用途。用 `skills` 引用已有技能目录名。新增技能时同步调整脚本中的 `SKILLS` 与 `GROUPS`。

## 生成和预览

在仓库根目录用 Python 3.10 或更新版本执行以下命令。

```sh
python docs/site/build.py
python docs/site/build.py --check
python -m http.server 8000 --bind 127.0.0.1
```

打开 [本地展厅](http://127.0.0.1:8000/)。检查命令会核对作品目录、技能、资源、代码行号和页面内容。提交时将生成的 `index.html`、`404.html`、`films/<slug>/index.html` 与清单和资源一并提交。修改已展示的提示词后也要重新生成。

## 更新微信群

站点和中英文 README 共用 [群二维码](../assets/wechat-group.png)。换图时，在 `build.py` 的 `community()` 中同步修改 `data-until` 和提示文字，核对两版 README 的说明，再生成页面。到期后网页隐藏旧码，引导读者查看仓库的入群信息。
