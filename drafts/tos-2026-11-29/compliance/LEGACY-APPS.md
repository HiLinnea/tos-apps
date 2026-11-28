# 原有五个应用的镜像核查结论

核查日期：2026-11-29。全部为匿名公开查询，未使用任何凭据。结论分三类：**已可打包**、**需先解决硬障碍**、**无法满足 TOS 硬规则**。未找到证据与确认不存在是两件事，下面分别标注。

## 汇总

| 应用 | 建议锁定镜像 | amd64 | arm64 | 镜像默认用户 | TOS 可打包性 |
| --- | --- | --- | --- | --- | --- |
| LobeChat | `lobehub/lobe-chat:1.143.3` | ✅ | ✅ | `nextjs`（非 root） | **已出双架构包** |
| IYUUPlus | `iyuucn/iyuuplus:latest`（无版本 tag） | ✅ | ✅ | root（s6 `/init`） | 需先解决非 root 与无版本 tag |
| 为知笔记 | `wiznote/wizserver:latest`（无版本 tag） | ✅ | ✅ | root，监听 80 | 需厂商书面授权 + 非 root 方案 |
| 节点小宝 | `ionewu/owjdxb:v4.3.5` / arm64 用 `owjdxb_a64:v4.3.5` | ✅ | ✅（换镜像名） | root | **违反 host 网络禁令，不能合规上架** |
| NoneBot2 | 无官方运行时镜像；官方只提供 `nonebot/nb-cli:1.7.4` | ✅ | ✅ | root（CLI，无特权需求） | 必须自建应用镜像 |

## LobeChat（已完成）

- 官方 workflow 构建，label `org.opencontainers.image.source` 指向 `github.com/lobehub/lobe-chat`；`1.143.3` 索引 `sha256:b2d24545…af35d872`，amd64/arm64 均存在。
- 镜像本身已是非 root：`User=nextjs`，镜像内 `/etc/passwd` 实测 `nextjs:x:1001:1001`，因此 compose 写 `user: "1001:1001"`。端口 3210 > 1024，无需提权。
- 无 VOLUME：默认是**无状态**部署，会话存浏览器侧；多用户/知识库要外接 Postgres，这属于用户自己配置，不在本包范围内。
- 许可：LobeHub Community License（Apache-2.0 附加条款）。**直接使用官方镜像可以；基于它修改并分发衍生作品需要商业授权。** 本包只按 digest 引用上游镜像，未修改、未再分发。许可全文已随包内 compose 注释附带，Apache-2.0 全文按其链接获取。
- 健康检查用镜像里的 `/bin/node` 发 HTTP 请求，不依赖 curl/wget。
- 风险已写入商店文案：默认无访问密码，能访问端口的人都能消耗你的模型额度。

## IYUUPlus（需先解决两个障碍）

- 仓库 `ledccn/iyuuplus-dev` 的 LICENSE 为 **MIT**（版权行沿用 webman 作者 `walkor@workerman.net`）；旧仓库 `ledccn/IYUUPlus` 为 Mulan PSL v1；文档站声明 MIT。保留原始版权声明即可。
- 镜像 `iyuucn/iyuuplus:latest` 索引 `sha256:9abac32a…c76ce4ee`，含 amd64/arm64/386/armv6/armv7。**只有 `latest`**，没有版本 tag，只能靠 digest 固定。
- 硬障碍一：`User` 未设置，`Entrypoint=/init`（s6-overlay）以 root 拉起 nginx + MariaDB 并写 `/data`，**且没有 PUID/PGID**。要满足 TOS 的非 root 要求，需要实测能否降权、或自制镜像重排 s6 服务；两者都未做，所以暂不生成包。
- 硬障碍二：功能本身要求填 iyuu.cn token 与账号，并访问 PT 站点与下载器 API；`IYUU_REPO_URL` 还指向 gitee，存在运行期拉源码的路径。这些必须在文案里讲清楚，不能宣传为“离线可用”。

## 为知笔记（需厂商授权）

- 服务端**闭源**：`WizTeam` 组织下只有客户端/SDK/编辑器仓库，**不存在 wizserver 服务端仓库**，也没有可读的应用许可文件（这是“确认不存在”，不是“没找到”）。镜像 label 里的 `GPL-2.0-only` 属于 CentOS 基础镜像，不是本软件许可。
- 镜像 `wiznote/wizserver:latest` 索引 `sha256:f30fba68…30db2a1`，含 amd64/arm64/armv7；**仅 `latest`**，最后推送 2022-11-23，基础镜像 CentOS 2020 快照（EOL）。
- `User` 未设置（root），`Cmd=bash /wiz/app/entrypoint.sh`，官方文档一律 `-p 80:80`，不支持 PUID/PGID。普通用户绑不了 80，直接加 `user:` 会失败。
- 结论：**在拿到厂商再分发书面许可、并解决非 root + 80 端口之前不打包。** 这条不是技术调优能绕过的。

## 节点小宝（不能满足 TOS 硬规则）

- 厂商拓维网络（`ionewu`）官方镜像：`ionewu/owjdxb:v4.3.5`（amd64）与 `ionewu/owjdxb_a64:v4.3.5`（arm64）——**同一 tag 不含双架构，必须换镜像名**。
- 专有闭源：`ionewu` 组织下没有本产品源码或许可证文件（确认不存在）。另需法务注意：该组织下有 `rustdesk`、`hbb_common` 分支（上游 AGPLv3），镜像是否含相关组件需 SBOM 才能定论。
- 官方要求 `--network host` + `/dev/net/tun` + `NET_ADMIN`/`SYS_ADMIN`，`User` 未设置（root），基础镜像 Ubuntu 18.04（EOL）。
- **TOS 明确禁止普通应用使用 host 网络，也不接受 privileged 级权限。** 这不是“还没测”，而是与硬规则直接冲突。若仍要上架，只能由厂商提供不需要 host 网络/TUN 的版本，或走平台方特批——本仓库不做这种假设。

## NoneBot2（必须自建镜像）

- `nonebot/nonebot2` 在 Docker Hub **404，确认不存在**官方运行时镜像。官方部署文档要求用户用 `nb docker generate` 自己生成 Dockerfile/Compose 再构建。
- 官方唯一预构建镜像是 `nonebot/nb-cli:1.7.4`（索引 `sha256:7c610838…3dd9bcf43`，amd64/arm64），`Entrypoint=["nb"]`，是 **CLI/脚手架**，不是机器人运行时。
- 框架与 CLI 均为 MIT。若要做“开箱即用”的 NoneBot 应用，需要我们自己锁版本构建镜像、出 SBOM、承担长期维护——和 Drawnix/Excalidraw 一样属于“需要镜像构建环境”的工作，当前环境没有 Docker。

## 对已上架三个应用的复检提示

- **NapCat**：`mlikiowa/napcat-docker:v4.18.42` 已 404，命名空间公开仓库为 0，上游 README 只剩 “Ending”。已上架版本新装会失败，**需要撤回或换源**。
- **IYUUPlus／为知笔记若日后上架**：两者都只有 `latest`，一旦上游重推同名 tag，用户重装就会拿到不同二进制；必须用 digest 固定，并在文案里说明“无版本 tag”。
