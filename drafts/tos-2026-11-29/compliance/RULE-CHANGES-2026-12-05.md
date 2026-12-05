# 官方规则变更复核（2026-12-05）

复核时间：2026-12-05（Asia/Shanghai）。方法：重新拉取官方 `terramaster-tos/tos-app-pkg-tools` 文档，与本地缓存逐行 diff，并核对仓库提交历史。

## 一、结论摘要

| 文档 | 状态 | 影响 |
| --- | --- | --- |
| 09_Docker_Development.md | **有变更**（2026-12-01 提交 750aae9，+22/−17） | 镜像源放开到 ghcr.io / quay.io |
| 16_Review_Standards.md | **逐行 diff 完全一致** | 审核标准未变 |
| README.md | 版本仍为 v2.7 / 2026-05-27（未升版号，但正文已改） | 不能靠版号判断规则 |
| 10_Permission_Model.md | 本次抓取复核 | 见第三节 UID 指引 |
| Incentive-Program/（新增） | **2026-12-04 新增两份表单** | 自研奖励计划，见第四节 |
| agent-api/README.md | 抓取复核 | §6.5.6 明确平台**不校验**镜像来源，来源由人工审核把关 |

## 二、唯一实质性放宽：镜像源不再限 Docker Hub

旧文（已作废）：

> **Image Source (Docker Hub Only)**: All Docker images must come from Docker Hub. Non-Docker Hub images will be rejected outright. … ghcr.io, quay.io … are currently not supported.

新文：

> All Docker images must be hosted on public image registries. Supported registries currently include **Docker Hub (hub.docker.com)**, **GitHub Container Registry (ghcr.io)**, and **Quay.io**. Images must be publicly accessible. Self-hosted private registries and unverified personal images with insufficient documentation will be rejected.

优先级表新增第 4 档“Other supported public registries”（`ghcr.io/...`、`quay.io/...`）；被拒档改为“Unsupported/Private registries”与“Unverified personal images”。同时 “Unverified personal images” 的限定词从 “on Docker Hub” 去掉了，即**未经验证的个人镜像在任何仓库都可能被拒**，这条反而更严。

同节其余两条也确认保留：

- §9.4-3 禁止在镜像或 compose 中硬编码密码、token、secret，应使用环境变量或 `.env`。
- §9.4-5 **以 root 运行被严格禁止**，`--privileged` 严格禁止，必须通过 `user` 字段指定非 root 用户。
- §9.4-4 提交前需用 `docker scan` 或 `trivy` 扫描。

## 三、10_Permission_Model 的 UID 指引（对本批有直接影响）

原文要点：

> The platform resolves the container user at install time and runs `chown` on the host-side mounted directories under the application data root… The safe practice is therefore to make the compose `user` UID:GID **match the UID:GID the platform assigns to the application — for third-party Docker applications this is normally `1000:1000`**.

> **Pending platform confirmation:** … the exact ownership rules it applies to the directories it pre-creates, are platform behaviours this guide does not yet state.

含义与风险：

- 平台在安装时会对挂载目录执行 chown，但**它到底按 compose 的 `user` 还是按固定 1000:1000 来 chown，官方自己说还没定论**。
- 因此 `1000:1000` 是**两种解释下都成立**的取值；而 65532、10001 这类只有在“平台按 compose user chown”时才成立。
- 本批有 6 个规格用了非 1000 的 UID：`linnea-homebox`/`homebox-arm`（65532）、`linnea-memos`/`memos-arm`（10001）、`lobechat`/`lobechat-arm`（1001）。

逐项判断：

| 应用 | 现状 | 结论 |
| --- | --- | --- |
| Homebox ×2 | 65532:65532，有 `./data` 挂载 | **建议改 1000:1000**。镜像只是普通 Go 二进制，不依赖固定 UID；`/data` 由平台 chown 后即可写 |
| Memos ×2 | 10001:10001，有 `./data` 挂载 | **建议改 1000:1000**。已从镜像提取 `entrypoint.sh`（sha256 `ea52ddd9…`）确认：只有 `id -u` 为 0 时才 chown 并 su-exec，非 root 启动会**直接跳过**，所以容器 UID 必须与目录属主一致——用平台默认的 1000 最稳 |
| LobeChat ×2 | 1001:1001，**无任何挂载** | 暂不改。没有 bind mount 就没有 chown 问题；1001 是镜像内 nextjs 的真实 UID |

## 四、新增：自研应用奖励计划（2026-12-04）

新增 `Incentive-Program/original-app-reward-form-cn.md` / `-en.md`，是**奖励申请表**，与上架审核是两件事。

- 投递方式：填表后发 `developer@terra-master.com`，主题 `自研奖励申请 - 应用名称`，正文写**应用提交记录编号**。
- 分类与金额（表单 E 栏“内部审核栏”列明）：
  - **标准化封装：$15（单架构）/ $20（双架构）**
  - 自研 Tier 1：$30 / $35；Tier 2：$50 / $60；Tier 3：$100 / $120；Tier 4：$200 / $240
  - 不符合获奖条件：不予奖励
- 双架构加成按最终档位适用：Tier 1 +$5、Tier 2 +$10、Tier 3 +$20、Tier 4 +$40。
- 表单明确要求如实披露上游项目、版本、许可证，并声明“不会将上游项目或他人成果申报为本人/本团队的原创成果”。

对本批的意义：这些包是**上游镜像的部署配置封装**，B 栏“应用代码来源”应如实填“基于开源项目二次开发”或“基于其他第三方软件/组件开发”，**不能报成自研 Tier**。按“标准化封装 + 双架构”算，$20/个。

## 五、未被规则改动影响的部分

- 四文件包结构、`config.ini` 必填字段、`x-app-meta`、`DockerEngine` 依赖、禁止 privileged / host 网络、bind mount 优先、`restart: unless-stopped` 等要求均未变。
- `platform` 仍只接受 `x86_64` / `aarch64` 单值，多架构必须分别构建、分别提交。
- §16 第一章“Architecture adaptation: x86_64 / aarch64 dual tested separately and passed”仍在，即双架构仍需分别实测——这一点没有放宽。

## 六、按新规则可以继续做的事

ghcr.io 解禁后，此前卡住的 **Linkwarden** 与 **Karakeep** 已可匿名拉取核验：

| 镜像 | 索引摘要 | 架构 | User | 端口 |
| --- | --- | --- | --- | --- |
| `ghcr.io/linkwarden/linkwarden:latest` | `sha256:7c11fde5…70ae46` | amd64 + arm64 | 未设置（root） | 3000 |
| `ghcr.io/karakeep-app/karakeep:latest` | `sha256:d469e928…bf726e` | amd64 + arm64 | 未设置（root） | 3000 |

但两者都是**多服务应用**，单容器包无法启动：

- Linkwarden 的 Cmd 先跑 `prisma migrate deploy`，必须有 `DATABASE_URL`（PostgreSQL）；搜索另需 Meilisearch/Typesense。
- Karakeep 入口是 `/init`（s6），官方部署含 Chrome 抓取与搜索服务。

TOS 的分发包是**单容器**模型（`container_name` 必须等于应用 ID，`x-app-meta` 只指向一个端口），因此这两个应用要先解决“数据库/浏览器从哪来”才能打包，不能只靠引用镜像。
