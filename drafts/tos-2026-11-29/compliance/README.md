> **2027-01-01：** 试了 Node-RED / Flatnotes / PicoShare / PairDrop 上新，平台确认这些应用（ID）均已被占用，负责人确认都有了，已放弃并清理测试 App；审核队列不变（19 已上架、11 在审）。

> **2027-01-01：** Gitea x86_64 被暂停（App Center 打不开界面），已把 start_period 120s→300s 并去掉 beta 后重提。当前 19 已上架、11 在审、0 暂停。

> **2026-12-31：** 已上架 19 个。新增 4 个（Navidrome ARM、Komga x86_64、Syncthing x86_64、Memos x86_64）。Koishi x86+ARM 已撤回止损；Syncthing ARM 换 help 链接后再试一次。当前 11 在审。

> **2026-12-27 止损完成：** 8 个 on-hold 版本及 ntfy / File Browser 的 ARM 在审版共 10 个版本已撤回。当前 **15 已上架、17 在审、0 暂停**（累计撤回 87 条记录）。

> **2026-12-27 邮箱反馈已核对：** 已通过 QQ 邮箱 IMAP 读取 127 封评审邮件。**15 个已上架**（新增 9 个），19 个在审，8 个被暂停。已修复并重提：Syncthing 两个版本（help 链接 404 → 换可用地址）、Koishi 两个版本（上游 entrypoint 的 chown 在 1000:1000 下 EPERM → 改用不带 chown 的等价引导脚本）。

# TOS 适配合规记录：第一批四项

**状态：6 个版本已确认进入审核（3 个 x86_64 + 3 个 aarch64），但都未完成 TOS 实机验收。** 提交明细见 [SUBMISSIONS.md](SUBMISSIONS.md)。

检查日期：2026-11-29（Asia/Shanghai）。重复应用不作为排除理由。

## 当前结论

| 项目 | 许可 / 上游 | 当前产物 | 必须解决的事项 |
| --- | --- | --- | --- |
| Homebox 0.27.1 | AGPL v3；sysadminsmedia/homebox，源自 hay-kot | 已提交审核：`linnea-homebox`(x86_64) + `homebox-arm`(aarch64) | 内嵌 pepper 初始化脚本在真实 TOS 上的行为；65532 数据权限；两架构实机测试 |
| FileCodeBox 2.9.0 | LGPL v3；vastsa/FileCodeBox | 已提交审核：`filecodebox` + `filecodebox-arm` | 非 root（1000:1000）出厂为 root，必须实测；前端许可覆盖；游客上传/MCP 默认无令牌 |
| Drawnix 0.4.1 | MIT；plait-board/drawnix | 未提交：去遥测 HTML 已就绪，派生镜像未构建 | 需要 Docker 构建镜像；探针；8080 端口；BusyBox GPL-2.0 义务 |
| Excalidraw | MIT；excalidraw/excalidraw | 已确认固定镜像内存在 Simple Analytics 并生成去遥测 `index.html`；派生镜像草案未构建 | 派生镜像需构建与两架构测试；默认字体 CDN 外联需说明；BusyBox GPL-2.0 义务；协作/云功能不得虚标 |
| LobeChat 1.143.3 | LobeHub Community License；lobehub/lobe-chat | 已提交审核：`lobechat` + `lobechat-arm` | 默认无访问密码；两架构实机测试 |
| Navidrome 0.60.3 | GPL-3.0；navidrome/navidrome | 已提交审核：`linnea-navidrome` + `navidrome-arm` | 镜像默认 root，需实测非 root 与 `/data` 写权限；媒体库目录需自行放文件 |
| Gitea 28.4.0 | MIT；go-gitea/gitea | 已提交审核：`linnea-gitea` + `gitea-arm`（官方 rootless 镜像，1000:1000） | SSH 未映射；`etc/` 与 `data/` 需 1000 可写；ROOT_URL 需按实际地址修改 |
| File Browser 2.63.23 | Apache-2.0；filebrowser/filebrowser | 已提交审核：`filebrowser` + `filebrowser-arm`（镜像 User=user/1000） | 容器内 80 端口依赖 Docker 允许非 root 绑定；可读写挂载目录，需限制访问 |
| Uptime Kuma 2.5.12 | MIT；louislam/uptime-kuma | 已提交审核：`linnea-uptime-kuma` + `uptime-kuma-arm`（官方 rootless 镜像，node=1000） | 数据在 `/app/data` 需 1000 可写；仅监控自有主机 |
| Vaultwarden 1.37.5 | AGPL-3.0；dani-garcia/vaultwarden | 已提交审核：`linnea-vaultwarden` + `vaultwarden-arm`（改 8080，1000:1000） | 首账号需 ADMIN_TOKEN；`data/` 含 rsa_key 必须备份；非 root 未实测 |
| Memos 26.11.3 | MIT；usememos/memos | 已提交审核：`linnea-memos` + `memos-arm`（10001:10001） | 数据目录需 10001 可写；注册后应关闭公开注册 |
| Actual Budget 26.11.0 | MIT；actualbudget/actual | 已提交审核：`actual-budget` + `actual-budget-arm`（1000:1000） | 数据目录需 1000 可写；服务器密码丢失不可恢复 |
| changedetection.io 0.70.4 | Apache-2.0；dgtlmoon/changedetection.io | 已提交审核：`changedetection` + `changedetection-arm`（1000:1000） | 非 root 下 playwright 可能受限；仅监控获授权站点 |
| Linkding 1.47.0 | MIT；sissbruecker/linkding | 已提交审核：`linnea-linkding` + `linkding-arm`（1000:1000） | 数据目录需 1000 可写；归档功能占空间 |
| Syncthing 2.1.7 | MPL-2.0；syncthing/syncthing | 已提交审核：`linnea-syncthing` + `syncthing-arm`（1000:1000） | 入口在非 root 时直接 exec、不 chown；同步端口 22000 需映射 |
| Komga 1.30.2 | MIT；gotson/komga | 已提交审核：`komga` + `komga-arm`（镜像内含 ubuntu uid 1000） | config 与 books 需 1000 可写；扫描大库耗 CPU |
| Mealie 3.32.0 | AGPL-3.0；mealie-recipes/mealie（ghcr.io） | 已提交审核：`linnea-mealie` + `mealie-arm`（1000:1000） | 镜像原本 root+911，本包直接以 1000 运行；`/app/data` 需 1000 可写；属未实测配置 |
| n8n 1.111.0 | Sustainable Use License 1.0；n8n-io/n8n（ghcr.io） | 已提交审核：`linnea-n8n` + `n8n-arm`（镜像本身即 node/1000） | 非 OSI 许可，已如实披露；工作流可执行代码，需信任来源 |
| Audiobookshelf 2.38.0 | GPL-3.0；advplyr/audiobookshelf（ghcr.io） | 已提交审核：`linnea-audiobookshelf` + `audiobookshelf-arm`（1000:1000） | 上游默认监听 80，本包用 PORT=13378 改高端口 |
| ntfy 2.38.3 | Apache-2.0 OR GPL-2.0；binwiederhier/ntfy | 已提交审核：`ntfy` + `ntfy-arm`（1000:1000） | 上游监听 80，本包用 NTFY_LISTEN_HTTP 改 8080；默认无认证 |
| TriliumNext 0.107.0 | AGPL-3.0；TriliumNext/Trilium | 已提交审核：`linnea-trilium` + `trilium-arm`（1000:1000） | 入口原本 root 做 chown，本包跳过；数据目录权限必须实测 |

其余四个原应用（IYUUPlus、为知笔记、节点小宝、NoneBot2）的镜像核查结论与阻塞原因见 [LEGACY-APPS.md](LEGACY-APPS.md)：其中节点小宝要求 host 网络与高权限，与 TOS 硬规则冲突；为知笔记服务端闭源、需厂商书面授权；IYUUPlus 需先解决非 root；NoneBot2 需自建镜像。

许可证允许开源使用不等于商标、所有依赖/素材和镜像重分发已经全部获得核验。这里没有作出“无漏洞”“无后门”“零外联”的保证。

> **2026-12-05 实测规则：** 平台的 `.lang` 解析器把 ASCII `;` 当作注释起点，会静默截断整个值。包括 `important`。生成器已自动替换这两个字符，并有回归测试与 [check_lang_chars.py](../check_lang_chars.py) 守门。详情见 [SUBMISSIONS.md](SUBMISSIONS.md)。

> **2026-12-08 首批审核反馈：** Komga 已安装并启动成功（继续审核）；ntfy 因显示名重复与 **缺 `NTFY_BASE_URL` 导致启动失败** 被判 Not Passed；Audiobookshelf(ARM) 因用 `PORT` 改容器端口而安装失败被拒。四个应用已按报告整改并重提，详情见 [SUBMISSIONS.md](SUBMISSIONS.md)。

隐私政策：https://github.com/HiLinnea/tos-apps/blob/main/PRIVACY-POLICY.md · 第三方接口：https://github.com/HiLinnea/tos-apps/blob/main/THIRD-PARTY-APIS.md

## 官方规则变更（2026-12-05 复核）

官方仓库 2026-12-01 修改了第 9 章（第 16 章审核标准逐行未变），并新增自研奖励计划表单。要点：

- **镜像源放开**：除 Docker Hub 外，现在接受 **ghcr.io** 与 **quay.io**；仍拒绝自建私有仓库与"未经验证、缺少文档的个人镜像"（此限定已不再局限于 Docker Hub）。
- **root 运行仍被严格禁止**，`--privileged` 严格禁止，必须用 `user` 指定非 root。
- **UID 采用 1000:1000 更稳**：第 10 章说平台安装时会对挂载目录 chown，且"第三方 Docker 应用通常分配 1000:1000"，但精确规则官方自认待确认。因此 `1000:1000` 在两种解释下都成立。
- 双架构仍需分别实测，未放宽。

完整 diff 与影响分析见 [RULE-CHANGES-2026-12-05.md](RULE-CHANGES-2026-12-05.md)。

> **2026-12-20：Mealie 已全部撤回（止损）。** 两次审核都只说“未通过必装前检查”而无具体失败项，不再盲相重提。目前 **6 个已上架**、**35 个在审**；仅 actual-budget-arm 仍处于被暂停状态。

> **2026-12-19：TriliumNext(x86_64) 已上架**，累计 6 个版本 published。actual-budget-arm 因启动失败被暂停，已从镜像 Dockerfile 定位到 UID 冲突（镜像 /data 属主 1001:1001，此前用 1000:1000），两个架构均已改 1001:1001 重提。

> **2026-12-18 进展：首批上架成功。** 已有 5 个版本状态为 published：Audiobookshelf (ARM)、changedetection.io (ARM)、Komga (ARM)、Linkding (ARM)、n8n (x86_64)。
> 另有 4 个 x86_64 版本被暂停（actual-budget、filebrowser 因显示名重复 P3；komga、mealie 待复核），已整改重提。

## TOS 规范复核

依据 [官方 Docker 规范](https://github.com/terramaster-tos/tos-app-pkg-tools/blob/main/TOS%207%20Application%20Development%20Guide/09_Docker_Development.md) 和 [审核标准](https://github.com/terramaster-tos/tos-app-pkg-tools/blob/main/TOS%207%20Application%20Development%20Guide/16_Review_Standards.md)：

- Docker 包根目录只能有四项。不能直接追加 LICENSE/README 作为第五个包文件。
- Docker Hub 来源、显式非 root UID:GID、持久化卷、健康检查；禁止 privileged，普通应用不能 host 网络。
- 提交前还需要漏洞扫描和实际安装/启动/停止/卸载测试；API 解析通过不代表这些项目合格。
- 本批采用固定 tag+digest。**本次读取的官方第 9 章没有禁止 `latest` 的条款，示例甚至使用 latest。** 不应把旧本地预检器的禁止 `latest` 策略说成已证实的平台自动门禁；更不能为了避开 latest，选择明显过时的 Excalidraw 镜像。纯 digest 同样不可变，但是否接受其版本标识仍需平台/人工审核确认。
- 第 9 章运行流程描述了平台对挂载目录进行用户解析和 chown；这提供适配依据，但不替代 65532、bind mount、旧数据迁移的实机验证。

Homebox 将上游完整许可和来源写入 compose 的 YAML 注释，语言说明也声明许可、非官方身份、源代码及启动限制。仍须验证安装/商店展示是否保留并有效提供这些声明；不能只因为字符串存在就声称合规审核通过。

## 双架构（x86_64 / aarch64）

官方第 9 章明确 `platform` 只接受 `x86_64` 或 `aarch64` 单值，不支持 `all`；多架构必须**分别构建、分别提交**，包名带架构后缀。因此本目录为每个声明的架构各生成一份四文件包：

- `pkg/<appid>-x86_64.tar.gz` 与 `pkg/<appid>-aarch64.tar.gz`；两份除 `config.ini` 的 `platform` 字段外，其余三个文件字节完全一致（`verify_dual_arch.py` 校验）。
- 同一应用的两个架构必须分别走一次“创建版本 → 校验 → 确认”，不能用一个包冒充双架构。

已声明双架构并已生成两份包：Homebox、FileCodeBox、LobeChat、AstrBot、青龙面板、Koishi、Jellyfin（Jellyfin 只是备料，其版本仍处已撤回状态，未获重新提交授权；FileCodeBox 的普通用户运行方式尚未实测）。三张候选镜像与上述四个已上架镜像的 amd64/arm64 描述符均已从 Docker Registry 直接读取并逐层校验 SHA-256，见 `evidence/*-image-inspection.json` 与 `evidence/published-images-dual-arch.json`。

**已确定的提交策略：先只提交 x86_64。** aarch64 包保留为待测产物；在该架构实机通过前不提交、也不在商店描述里声称已支持 ARM。双架构要分别提交两个版本记录。

> **2026-11-29 更新（按用户指示变更）**：平台一个应用只有一个 `platform`，所以 ARM 走**独立应用**（`<id>-arm`）。三个 ARM 版本已按要求**跳过实机验证直接提交**，`config.ini` 的 `platform=aarch64` 与注册值一致。这与审核标准"双架构分别测试通过"的要求不符，人工测试环节存在被退回风险，已记录在 [SUBMISSIONS.md](SUBMISSIONS.md)。

实机验收按 [RUNTIME-TEST-CHECKLIST.md](RUNTIME-TEST-CHECKLIST.md) 逐架构执行，结果需回填原始证据（命令输出、日志、`stat`/`docker inspect` 片段），不接受“看起来正常”。

**仍未满足的门禁：** 没有任何 aarch64 硬件或模拟运行证据。镜像存在 arm64 描述符只证明可拉取对应二进制，不证明该二进制在这版 TOS、这个内核、这套挂载权限下能启动。真实审核要求“x86_64 / aarch64 双架构分别测试通过”，所以两个包都必须在对应设备上跑通才能提交，缺一架构就只能按单架构提交。

已发现的问题（本轮实测）：

- **NapCat 镜像已不可拉取。** `mlikiowa/napcat-docker:v4.18.42` 现在 Docker Hub 返回 404，`mlikiowa` 命名空间公开仓库数为 0；上游 `NapNeko/NapCatQQ` README 仅剩 “Ending”，官方文档自述定位为 x64 平台。已上架的 NapCat 版本因此处于“新装会失败”的状态。本地私有备份 `HiLinnea/NapCatQQ-backup` 经确认只是**源码快照**（无 release 资产、根目录无 Dockerfile），不能用它直接产出可拉取镜像。已决定：暂不提交、暂不改写；需要用户确认本地是否另有 `docker save` 镜像归档，或改用可核实的社区镜像，否则应撤回该版本。
- Koishi 的固定 digest `sha256:5f8b1ea8…` 同时是 `latest` 与 `v1.16.0` 的索引摘要（2026-02-28 构建），amd64/arm64 均存在；但包内声明的应用版本是 4.18.11，该镜像内部的 Koishi 版本仍未经运行核对。

## 已固定的 Docker Hub 镜像

- Homebox：`sysadminsmedia/homebox:0.27.1-rootless@sha256:6bb4472e91d3084d292ce654772e26df765d01aa0d38aa7077a7bb07b7d44ac7`
- FileCodeBox：`lanol/filecodebox:2.9.0@sha256:1f8dcf00c31a2ee6861ae61e45b9b76fa41358beff827c370c10da4e517f9e2b`
- Drawnix：`pubuzhixing/drawnix:v0.4.1@sha256:1faa5576e4bb70fc6d78a0f0d9b406dd4db9f966a96c53d62ed05b7b02f31c43`

以上均由 Docker Hub 精确 tag API 读取，列出 linux/amd64、linux/arm64。草稿只声明 TOS x86_64，未声称 ARM TOS 可安装。OCI 配置检查仅说明镜像元数据与启动配置，不是实际运行证明。

Excalidraw 官方当前 workflow 只推 latest，现代镜像需用 digest 固定；不把旧 `sha-*` tag 当作新版本，不编造版本号。

## Homebox 草稿启动要点

[规格](../apps/homebox.json) 使用 UID:GID 65532:65532、主机端口 17745、容器端口 7745、`./data:/data`、原生 wget HTTP 探针、drop ALL capabilities、no-new-privileges。capability 收紧也需要运行测试。

该上游版本启动时要求 `HBOX_AUTH_API_KEY_PEPPER` 至少 32 字节。TOS 规范明确“compose 是静态配置，没有动态参数匹配”，公开文档里也没有安装时输入 secret 的字段，所以**没有**采用 `${VAR:?}` 让用户自行注入。改用 compose 内嵌的初始化脚本（[scripts/homebox-entrypoint.sh](../scripts/homebox-entrypoint.sh)）：

- 仅当外部完全没有提供 pepper 时，才以 65532 身份用 `/dev/urandom` 生成 48 字节，base64 成 64 字符；
- `mktemp` + `ln` 原子发布到 `/data/.tos-api-key-pepper`，0600，绝不覆盖已存在的文件；
- 已存在则校验长度与字符集，异常**直接失败**而不是重新生成；
- 全程不打印密钥，不放进命令行参数，最后 `exec /app/api "$@"` 保留信号传递。

注意：这是设计，不是已完成的验证。本机连 POSIX shell 都无法启动（Windows 沙箱禁止 MSYS2 建管道），7 项动态 shell 测试全部跳过，只有 4 项静态断言执行过。首次启动、并发初始化、坏文件、重装保留数据都必须在 NAS 上实测。

`CMD ["/data/config.yml"]` 保留上游默认参数，但**不要据此认为它读取 YAML**：该版本 `conf` 解析器只吃环境变量与命令行，这个位置参数实际被忽略。

NAS 上需确认端口未占用、bind 数据目录允许 65532:65532 读写；不建议 `chmod 777`，更不能通过 root/privileged 绕过。管理员可读到该 pepper 文件，不能宣传为“管理员不可见”。

显式 `HBOX_OPTIONS_ALLOW_ANALYTICS=false`、`HBOX_OTEL_ENABLED=false`。上游分析为 opt-in，但更新检查、条码、通知、SMTP、OIDC、外部存储等仍需抓包/浏览器 Network 观察；不能用“关闭分析”代替“所有流量都已审计”。

旧 hay-kot 项目已归档，迁移需先备份，再按当前项目文档验证兼容性；这里没有承诺任意旧库可直接升级。

## 其他项目具体整改

### FileCodeBox

- [v2.9.0 Dockerfile](https://github.com/vastsa/FileCodeBox/blob/v2.9.0/Dockerfile) 默认 root，但没有运行期必须 root 的 chown 初始化，因此草稿显式 `user: "1000:1000"`。**该镜像默认以 root 运行，改成普通用户属未实测配置**：若 `/app/data` 不可写会直接启动失败，必须在 NAS 上验证后才知道。
- `/app/data` 包括数据库、WAL、启动锁和文件，必须整体可写。容器端口 12345，草稿映射 16260。
- `/health` 在尚未完成初始化时可能返回 428；健康探针改用镜像自带的 Python：GET `/` 带上 `Accept: text/html`，要求 200。这样首次向导阶段也算健康，且不依赖 wget/curl。
- 该 tag 构建时默认从两个独立前端仓库的 `main` 取内容，主仓库 tag 不足以重建准确镜像。本次已用镜像 OCI label 定位 Fronted2023 revision `81ec1cb2b525d805064dafcdedc544ba1286e29b`、Fronted/2024 revision `3a7c57288190db5832d85c8cf43207f888056429`，主项目 revision `42b2c29ccb56686847d075aebb3ce1893733f7b0`。仍须验证这些 revision 的源码可取得和许可覆盖；根 LICENSE 未发现不能据此断言侵权，也不能当作已确认允许重分发。
- LGPL v3 需要一并考虑其引用的 GPL v3 文本、适用的对应源码和修改说明；本批不提供自制镜像。
- 上游文档说明 MCP 默认无需 token、游客上传默认开启。初始化未加固前不要公网开放；TOS 桌面授权不应被误当作容器直连端口的应用认证。

### Drawnix

- [固定源码 HTML](https://github.com/plait-board/drawnix/blob/v0.4.1/apps/web/index.html) 无条件加载 `https://cloud.umami.is/script.js`。外联由浏览器产生，禁止容器出网不能阻止它；未发现可证实的禁用环境变量。
- 官方 README 推荐 `pubuzhixing/drawnix`，个人命名空间不自动等于无关第三方。
- 官方镜像基于 scratch 的静态 HTTP 服务，仅有 `/busybox-httpd`，不是完整 BusyBox；没有 shell/wget/curl。不能生成必然失败的 `CMD-SHELL wget`，也不能用“进程存在”冒充 HTTP 健康。
- 已完成：从已验证的镜像层提取真实 `home/static/index.html`（SHA-256 `af14d4f2…`），[补丁脚本](../patch_drawnix_html.py)只删除那 1 行 Umami 脚本，产出 `drawnix/build/index.html`（`73c4a032…`），并有单元测试保证差异只有这一行、且不含任何 umami 字符串。**不是**用源码 HTML 覆盖编译产物。
- 派生镜像草案见 [drawnix/build/Dockerfile](../drawnix/build/Dockerfile)：加入静态 busybox 作为 HTTP 探针、覆盖 index.html、改 8080 端口、恢复 `static` 用户。它**尚未构建**，本机无 Docker。
- 注意新增义务：BusyBox 是 GPL-2.0，一旦自制并分发镜像，就要提供其许可证文本与对应源码获取方式；只引用上游镜像时不存在这项义务。
- 在镜像可构建、可验证之前不创建 `apps/drawnix.json`：要么指向带遥测的镜像，要么指向不存在的镜像，两者都不应提交。

### Excalidraw

- [官方发布 workflow](https://github.com/excalidraw/excalidraw/blob/master/.github/workflows/publish-docker.yml) 在 release 分支 push 时构建 latest。
- **实测结论（本次直接提取镜像层）：固定镜像 `@sha256:f7ee194a…` 里 `usr/share/nginx/html/index.html` 确实会动态插入 `https://scripts.simpleanalyticscdn.com/latest.js`。** 这与"自托管无分析"的文档说明相矛盾；只改 `.env.production` 的 tracking 无效，因为这是构建好的产物。原始文件 SHA-256 `175070a3…`。
- 同一文件还显示：字体等静态资源默认从 `excalidraw.nyc3.cdn.digitaloceanspaces.com` 预加载，且当浏览器存在 `excplus-autoredirect=true` cookie 时会跳转到 `https://app.excalidraw.com`。前者是真实外联，必须在文案中说明；后者是上游的 OSS→云版引导，未修改。
- 已完成：用[补丁脚本](../patch_excalidraw_html.py)整段移除那个 `<script>` 元素（925 字节），产出 `excalidraw/build/index.html`（`af9ebe19…`），单元测试校验只少了一个脚本块、其余内容不变。**未改动** 其余 69 行。
- nginx 镜像默认 root（两架构 OCI `User` 均为空）且只暴露 80。普通用户绑不了 80，nginx 还要写 pid/缓存，所以仅加 `user:` 会启动失败。派生镜像草案见 [excalidraw/build](../excalidraw/build/Dockerfile)：pid 与临时目录移到 `/tmp/nginx`、监听 8080、切 `nginx` 用户、加静态探针。**尚未构建。**
- 许可义务：Excalidraw MIT；新增 BusyBox 为 GPL-2.0，随镜像分发需附许可证与源码获取方式。
- 自托管静态前端不等于已经部署实时协作、云保存等服务；商店描述不得承诺未部署的功能。

## 构建及验证

`pkg/` 下的归档是构建产物，可随时用 `python build_app.py apps/<spec>.json` 重新生成；已上传到 Release 的本地副本会被删除以省空间，因此 `manifest.json` 里对应条目显示 `file: null` 属正常。评审清单由 [gen_manifest.py](../gen_manifest.py) 从规格、归档与证据自动生成到 [manifest.json](manifest.json)：每个应用记录镜像、架构、归档 SHA-256、许可文件是否存在，以及注册表里该镜像的架构可用性。无法解析的镜像会被标成 `blocked_reason`，不会因为归档存在就算“可用”。

从打包目录执行：

```sh
python -m unittest -v test_build_app
python -m unittest -v test_homebox_init   # 需要可启动的 POSIX shell
python build_app.py apps/homebox.json      # 每个声明架构各出一份包
python build_app.py apps/homebox.json --platform aarch64
python verify_dual_arch.py
python preflight.py pkg/homebox-x86_64 --tar pkg/homebox-x86_64.tar.gz
```

证据已随开发资料保存；[采集脚本](../fetch_compliance_evidence.py) 使用公开 URL，无需令牌；缓存文件 SHA-256 与来源见 [清单](evidence/sources.json)。该脚本默认保留已有缓存，避免移动分支刷新后静默改变已审计资料。[镜像审计脚本](../inspect_public_images.py) 仅申请匿名 pull 授权，验证 OCI index/manifest/config 的 SHA-256，不运行容器，不读取开发者凭据。

构建脚本用于生成 TOS 部署配置，不声称可从主项目 tag 完全复现 upstream 多仓库/未锁定基础镜像的二进制。源码链接不代替适用许可证的完整 Corresponding Source 义务；后续如果实际再分发镜像，需要额外核查对应源码、构建依赖和全部第三方声明。

本次本地实测：生成器 14 项单元测试通过；Entrypoint 脚本 4 项静态断言通过，7 项动态 shell 测试因本机无法启动 POSIX shell（Windows 沙箱禁止 MSYS2 建立信号管道）而跳过，**这些动态行为尚未执行过**；Homebox 归档预检通过；构建可复现（连续两次字节一致）。`verify_dual_arch.py` 检查了 10 份双架构归档：`config.ini` 的 `platform` 与包名一致，两个架构间除 `config.ini` 外其余文件字节一致。五个镜像仓库的 amd64 与 arm64 OCI index/manifest/config 已从 Registry 直接读取并验证 SHA-256。Homebox 两架构均声明 User=nonroot、版本 label=0.27.1-rootless、source revision=`1fd28822634a3d5935c002d569559ef46530d4a0`；这仍不证明二进制版本或业务功能已实测。

当前只有本地配置/归档预检、镜像元数据校验与生成器单元测试通过。缺少 Docker、Trivy、TOS 真机（尤其 aarch64 设备）和浏览器运行证据。提交门禁仍为：

1. 解决每项启动与许可待办，保留完整源码/构建及依赖资料并公开实际链接；
2. 固定镜像拉取及版本核对，普通用户启动、健康、停止、重启、升级/备份/卸载测试；
3. **每个申报架构分别**在对应硬件上完成安装/启动/停止/卸载与功能测试（仅有 arm64 镜像摘要不算测试）；
4. 挂载权限与敏感路径检查、漏洞扫描、容器及浏览器外联观察；
5. 核实认证、TOS 用户权限和公网风险说明；
6. 再创建平台校验任务，确认校验通过后才考虑确认审核版本；双架构要分别提交两个版本记录。

本批未调用开发者平台创建应用、创建版本、确认或撤回任何已有版本。
