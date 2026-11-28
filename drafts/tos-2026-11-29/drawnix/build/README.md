# Drawnix 派生镜像（草案，尚未构建）

## 为什么需要派生镜像

固定上游镜像 `pubuzhixing/drawnix:v0.4.1@sha256:1faa5576…` 存在两个无法只靠 compose 解决的问题：

1. 页面在 `index.html` 里**无条件**加载 `https://cloud.umami.is/script.js`（已从镜像层实际提取确认，见 `../../compliance/evidence/drawnix-compiled-index.json`）。这是浏览器发起的请求，容器出网限制拦不住。
2. 官方镜像基于 `lipanski/docker-static-website`（scratch + 单个 `/busybox-httpd`），**没有 shell、wget、curl**，因此无法写出一个能真正验证 HTTP 的健康检查；`CMD-SHELL wget` 只会永远失败，`/busybox-httpd -h` 也不是探针。

## 这里有什么

| 文件 | 说明 |
| --- | --- |
| `index.html` | 由[补丁脚本](../../patch_drawnix_html.py)从镜像层原始文件生成，只删掉 1 行 Umami 脚本，其余字节不变 |
| `index.json` | 原始与补丁后文件的 SHA-256 记录 |
| `Dockerfile` | 草案：加入静态 busybox 作为探针，覆盖 `index.html`，改用 8080 端口 |

原始文件摘要：`af14d4f2a291e7fe570d323145c2acbe5cc40274e257cf938371a0959c8e724f`
补丁文件摘要：`73c4a0322dc880e86b540c0d447aa28d0c508e2ab00eaef7499e8a123796d49f`

## 构建前必须补齐

- **未构建、未运行、未扫描。** 本机没有 Docker，不能声称镜像可用。
- 构建后需确认：容器以 `static` 用户启动、8080 端口可访问、健康检查变 `healthy`、页面在浏览器 Network 中**不再**出现 `cloud.umami.is`，其余功能（画板、导出、本地存储）正常。
- 双架构需要分别 `--platform linux/amd64` 与 `linux/arm64` 构建，并分别测试。
- 重新分发镜像时还需满足许可：Drawnix 为 MIT；**BusyBox 为 GPL-2.0**，必须随镜像提供其许可证文本与对应源码获取方式。这些义务在"只引用上游镜像"时不产生，一旦自制并分发镜像就产生。
- `apps/drawnix.json` 尚未创建：在镜像可构建、可验证之前生成的包只能指向不存在的镜像或带着遥测，两者都不该提交。

## 参考资料

- 上游固定源码：[plait-board/drawnix v0.4.1](https://github.com/plait-board/drawnix/tree/v0.4.1)（MIT）
- 上游 `apps/web/index.html` 中的 Umami 标签即此问题的来源
- 基础镜像构建：[lipanski/docker-static-website](https://github.com/lipanski/docker-static-website)
