# 百度网盘随存随取 · baidu-pan-helper

在 WorkBuddy、Codex 或 Claude Code 中，把 AI 生成的作品存起来，下一次再按名字取回来。第三方个人工具，非百度官方产品。

[安装与 AK/SK 操作步骤](references/setup.md) · [技能规则](SKILL.md)

## 试试这几句话

> 把刚才生成的封面图存到我的百度网盘，放在“公众号/封面”下面。

> 查一下应用数据里有哪些文件名带“封面”的图片。

> 把“课程/英语/第二讲.pdf”下载到我的文稿目录，不要覆盖旧文件。

> 读一下“读书笔记/学习计划.md”，帮我列出这周的任务。

## 直接告诉你的 Agent

> 帮我安装 https://github.com/happypaul2139-svg/baidu-pan-helper 这个技能。

安装时由助手读取 SKILL.md，运行 scripts/setup_local.py prepare 检查本机环境。使用 Python 标准库和原生系统凭据库，无需安装第三方 Python 包。弹窗需要 Tk，Linux 持久化需要 Secret Service 和 /usr/bin/secret-tool。

> 我已创建个人应用，请帮我连接百度网盘，直接打开本机配置窗口。

<details><summary>手动安装备选方案</summary>

如果用 Codex，可以在终端安装到个人技能目录：

```sh
git clone https://github.com/happypaul2139-svg/baidu-pan-helper.git "$HOME/.agents/skills/baidu-pan-helper"
```

Claude Code 将目标改为 `$HOME/.claude/skills/baidu-pan-helper`。WorkBuddy 先克隆到本地普通目录，再使用客户端提供的本地技能导入入口。若所在版本仅支持文件上传，请让具备本机执行能力的助手直接按本地 SKILL.md 运行。没有网络、安装权限或本地脚本执行能力的 Agent 无法直接安装使用。

</details>

## 首次使用

1. 需要能运行本地 Python 3.9+ 的助手。让助手从仓库安装，或把仓库克隆到对应技能目录。首次配置需要在百度网盘开放平台创建或复用自己的软件应用，详见 [接入指南](references/setup.md)。
2. 告诉助手“帮我配置百度网盘”。在本机弹窗填写自己的应用名称、AK 和 SK，然后在百度官方页面只授权应用目录。凭证保存在系统凭据库，后续读写时按需续期。无需自建服务器。若不希望保存，使用私人终端的 --once 模式。
3. 实际读写范围是“我的应用数据/你的应用名”。上传原样保留文件内容及元数据。请先核对当前账号和目标目录。

## 本地零授权体验

在仓库根目录运行，不联网，不创建云端文件。

```sh
python3 scripts/save.py plan README.md --app 示例 --folder 课程/资料
python3 -m unittest discover -s tests
```

## 能力边界

| 操作 | 限制 |
| --- | --- |
| 上传 | 单个非空普通文件，最高 4 GiB，另受平台限制。按需创建多级目录，遇同名停止。 |
| 浏览与搜索 | list 列一层，find 按文件名递归，默认 50 条，最多 500 条、200 个目录。 |
| 文本阅读 | 256 KiB 内的 UTF-8 文本，内容会进入调用方输出。 |
| 下载 | 最高 4 GiB，要求目标文件不存在，支持硬链接的本地文件系统。 |

不删除、不覆盖、不分享、不遍历其他应用。支持分片网络重试，不支持跨进程续传。详细数据边界和安装命令见指南。

[Apache License 2.0](LICENSE)
