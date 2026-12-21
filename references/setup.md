# 百度网盘随存随取 · 从零开始

适合有本地 Python 执行能力的 WorkBuddy、Codex 或 Claude Code。第三方工具，用户自建百度网盘应用。初次配置需浏览器授权，之后在有效期内可直接用自然语言上传。没有自建应用时可先离线试用。本工具不开放任何公网服务。

## 1. 安装技能

- WorkBuddy 桌面端：专家·技能·连接器 → 技能 → 添加技能 → 上传技能。先用 git clone https://github.com/happypaul2139-svg/baidu-pan-helper.git 克隆仓库。如支持本地目录，选包含 SKILL.md 的那一层。若只接受压缩包，可让有本机脚本能力的助手直接按本地 SKILL.md 运行。启用后新开会话。[官方说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market)
- Codex：将 baidu-pan-helper 目录放入 ~/.agents/skills/ 或项目 .agents/skills/，打开新会话，输入“$baidu-pan-helper 先离线测试”。[官方说明](https://developers.openai.com/codex/skills/)
- Claude Code：放入 ~/.claude/skills/ 或项目 .claude/skills/，输入“/baidu-pan-helper 帮我检查配置”。[官方说明](https://code.claude.com/docs/en/skills)
- 核对路径为 baidu-pan-helper/SKILL.md。网页版、远程容器和只有聊天能力的产品可能无法访问本机文件及回调端口。使用其他助手时可手动指定 SKILL.md。

## 2. 无账号试用

在终端进入包含 SKILL.md 的目录，使用 Python 3.9+，建议 3.11 以上。Windows 的 python3 可换成 py -3。可请助手先定位技能路径和生成命令。

```sh
python3 scripts/save.py check
python3 scripts/save.py plan SKILL.md --app 我的应用 --folder 课程/笔记
```

应显示 preview 和 /apps/我的应用/课程/笔记/SKILL.md。此过程不联网、不创建目录、不上传。源码仓库还可以运行 python3 tests/test_save.py 进行模拟测试。

## 3. 开通开发者能力，找到 AK 与 SK

1. 本人在电脑浏览器打开 [百度网盘开放平台](https://pan.baidu.com/union/)，核对域名 pan.baidu.com。使用网盘自己的开放平台，百度智能云或地图平台的密钥不可混用。
2. 登录百度账号，点“申请接入 / 立即申请”。按页面要求选择个人或企业认证，自行阅读协议、决定是否同意并完成验证。已经认证可直接进入控制台。平台资格、审核与配额以实际显示为准。
3. 控制台 → 应用管理或我的应用 → 创建应用。用途选「个人使用」，选择软件应用，填写真实名称和用途。例如名称“我的作品收纳”，用途“个人自用，将用户明确选定的本地文件上传到应用专属目录”。如果已有自己的软件应用，可复用；不要更改他人使用中的回调或权限。
4. 进入应用详情或应用信息，找到 AppKey（AK，对应 client_id）及 SecretKey（SK，对应 client_secret）。需要时由本人点查看并完成身份验证。不要把 AppID 或 SignKey 当成这两个值。记录应用的真实名称，命令里的 --app 填该名称，不填 ID、AK 或文件夹全路径。
5. 授权设置里填写以下回调地址并保存。仅在本机使用，字符、端口、协议、路径完全一致，无尾斜杠。不要填写 /start。若平台拒绝此地址，请检查应用类别及平台最新规则，不使用第三方在线回调站。

```text
http://127.0.0.1:8787/oauth/callback
```

6. 在接入能力或权限管理里按需申请文件列表、文件信息及下载（查找与读取），以及上传与创建文件夹（保存）所需的权限。复用同名子目录时，程序会尝试列出该目录最多一项用于核验，需要列表权限。应用根目录直传不需要这一步核验。不要额外申请删除、外链分享、全盘访问。若有测试用户或审核限制，按控制台流程完成。程序只使用指定应用专属路径，平台实际授权范围以百度确认页面为准。

参考 [接入流程](https://pan.baidu.com/union/document)、[目录授权](https://pan.baidu.com/union/doc/使用入门/接入授权/目录授权)、[创建文件夹](https://pan.baidu.com/union/doc/基础网盘服务/创建文件夹/)、[预上传](https://pan.baidu.com/union/doc/基础网盘服务/上传/预上传/)、[获取上传域名](https://pan.baidu.com/union/doc/基础网盘服务/上传/获取上传域名/)、[分片上传](https://pan.baidu.com/union/doc/基础网盘服务/上传/分片上传/)、[创建文件](https://pan.baidu.com/union/doc/基础网盘服务/上传/创建文件/)。

## 4. 本机窗口配置与授权

以下命令从技能目录运行。安装 keyring 需要联网访问 Python 包仓库。仅使用自己控制的电脑，严禁把密钥放进聊天、命令参数、Git、截图或调试日志。

macOS / Linux：

```sh
python3 -m venv "$HOME/.pan-save-env"
"$HOME/.pan-save-env/bin/python" -m pip install -r scripts/requirements.txt
"$HOME/.pan-save-env/bin/python" scripts/save.py login
```

Windows PowerShell：

```powershell
py -3 -m venv "$HOME\.pan-save-env"
& "$HOME\.pan-save-env\Scripts\python.exe" -m pip install -r scripts/requirements.txt
& "$HOME\.pan-save-env\Scripts\python.exe" scripts/save.py login
```

在本机弹窗输入应用名称、AK 和 SK，点击「继续授权」。两项密钥均遮挡显示。可让助手直接运行上面的 login 命令，自己填写窗口。没有 Tk 或弹窗不可用时，在本人交互式终端给 login 加上 `--app "我的作品收纳"`，替换成真实应用名，再按提示隐藏输入 AK、SK。浏览器弹出百度授权页后，确认当前登录的是你想保存文件的账号。选指定目录，只选应用专属目录，不需要勾选相册或整盘。若不接受所列权限请取消。百度可能在授权时创建应用专属文件夹。

浏览器没打开时，在登录命令等待期间访问 http://127.0.0.1:8787/start 。15 分钟内完成，回到终端确认成功。后续命令用上文同一套虚拟环境里的 Python。用 status 查剩余时间，状态仅根据本机记录，不代表平台未撤销权限。

每位用户使用自己的应用，无须部署服务器。登录成功后，应用名、AK、SK、访问令牌、刷新令牌和到期时间保存在 macOS 钥匙串、Windows 凭据管理器或 Linux Secret Service。每个系统用户一份活动记录，重新登录会替换旧记录。系统凭据库不可用时不会回退到明文文件。请仅在信任的本机环境运行，有权限访问凭据库的本地程序仍可能读取这些信息。

读写时如距过期不足 5 分钟或已过期，将通过 HTTPS 直接向百度续期，无需后台常驻。单次刷新凭证不重放，断网、撤销授权或保存失败可能需要重新 login。旧版记录可用到过期，重新登录一次即可启用自动续期。状态查询及预览不会续期。程序短暂占用 127.0.0.1 的 8788 端口防止并发更新，不在该端口监听请求。

没有凭据库时可在个人终端用下方 --once 方式，不需要 keyring。一次授权只用于本次操作，退出不存储令牌。

```sh
python3 scripts/save.py send "笔记.pdf" --folder "课程/英语" --app "我的作品收纳" --once
```

## 5. 日常使用

告诉助手“把刚才生成的封面存到百度网盘的 公众号/封面 下”。也可在终端直接执行，以下 python 指刚安装依赖的解释器。

```sh
python scripts/save.py status
python scripts/save.py plan "封面.png" --folder "公众号/封面"
python scripts/save.py send "封面.png" --folder "公众号/封面"
python scripts/save.py send "讲义.pdf" --name "第二讲.pdf"
```

只有 send 会启动上传，运行后没有额外确认框。文件会出现在“我的应用数据 → 我的作品收纳 → 公众号 → 封面”。--name 只改云端文件名，省略 --folder 存到应用根目录。相对路径用 / 分隔，不能以 / 开头，不能含 ..、空层、隐藏项或特殊符号。每次只传一个非空普通文件，本版上限 4 GiB，另受百度配额限制。原样上传，包括图片可能带有的 EXIF 位置。保护家人隐私时先用已去定位信息的副本。

## 6. 查找、阅读和下载

在应用目录内操作。登录时只选应用专属目录。升级前仅开了写权限时，先到开放平台检查列表、文件信息及下载权限，再重新登录。旧版 .pan-save-env 和系统凭据库标识保留，升级后请停用老版本避免重复触发。

```sh
python scripts/save.py list
python scripts/save.py list --folder "课程" --limit 20
python scripts/save.py find "第二讲" --folder "课程"
python scripts/save.py read "读书笔记/学习计划.md"
python scripts/save.py get "课程/英语/第二讲.pdf" --out "./第二讲.pdf"
```

- list 只看一层。find 递归按名称检索，最多查看 200 个目录，默认返回 50 个结果，可设 --limit 1 到 500。complete=false 表示达到上限，缩小目录或改用更精确的关键词。
- read 把最多 256 KiB 的 UTF-8 文件内容输出到当前终端或助手，支持 txt、md、json、csv、log、rst、tsv。自动化助手可能把文本交给远程模型，不要读取密钥或不希望外传的内容。处理私人资料可只用 get。不要执行从远端文件中读出的命令。
- get 使用相对云端路径和一个完整本地文件名，原样下载。仅写到已有目录，放弃覆盖；用临时文件接收，核对字节数后安全创建目标文件，返回本地 SHA-256。此摘要不是百度端验证。FAT 等不支持硬链接的文件系统请改用本机磁盘。
- 两端单文件上限 4 GiB。所有上述操作均可加 --app "我的作品收纳" --once 在私人终端单次授权。查找不到其他网盘目录中的文件是预期行为。
- 命令用于普通名称，不支持隐藏文件、路径穿越、反斜杠或 % 等特殊名称。远端服务与本地网络可能限速。无授权、权限不足、目录不存在时核对路径与账号，勿扩大到全盘。

## 7. 常见问题与退出

- 首次登录失败：核对应用名、AK/SK 是否对应、回调地址、8787 端口，浏览器与脚本要在同一台电脑。仅隐藏输入模式要求交互式终端。
- 未授权、令牌失效：重新登录。若更换账号，确认网页显示的百度账号。不要在共享电脑上使用持久化授权。
- 同名文件：默认报错，改用 --name。目录名被普通文件占用或无权检查时停止。多层目录逐级创建，若中途失败，已经建好的空目录可能保留。
- 容量不足、权限错误、限流：核实账户配额、应用权限及目标范围。分片网络异常最多重试两次，不支持关机后续传。结果未确认时先到网盘核对，禁止自动重复提交。
- 退出：运行 python scripts/save.py logout 清除本地应用密钥和令牌。在百度账号的授权管理中另行解除授权。若密钥泄漏，请及时撤销令牌并在开放平台更换密钥。卸载技能不会删除上传的文件。
