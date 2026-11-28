# Excalidraw 派生镜像（草案，尚未构建）

## 为什么不能直接用官方镜像

从固定镜像 `excalidraw/excalidraw@sha256:f7ee194a…`（2026-05-06 构建）的 OCI 配置实测：

| 项 | amd64 | arm64 |
| --- | --- | --- |
| `User` | 空（**root**） | 空（**root**） |
| `Entrypoint` | `/docker-entrypoint.sh` | 同 |
| `Cmd` | `nginx -g daemon off;` | 同 |
| 暴露端口 | 80 | 80 |

TOS 要求 compose 里显式写非 root 的 `user:`，而普通用户无法绑定 80 端口，nginx 还需要可写的 pid/缓存目录。所以直接给官方镜像加 `user: "101:101"` 会启动失败——这只是把问题藏起来，不是适配。

## 这里的方案

| 文件 | 作用 |
| --- | --- |
| `Dockerfile` | 基于固定 digest，换成非 root 的 nginx 配置，加入静态 busybox 供健康探针使用，改监听 8080，切到 `nginx` 用户 |
| `nginx.conf` | pid、body/proxy/fastcgi/uwsgi/scgi 临时目录全部放 `/tmp/nginx`；日志走 stdout/stderr；SPA 回退到 `index.html` |

与原镜像的差异只有这些，**不改动** `/usr/share/nginx/html` 下的前端资源。

## 构建前必须补齐

- **未构建、未运行、未扫描。** 本机没有 Docker。
- 构建后必须验证：`nginx` 用户可启动、8080 可访问、`/` 和深层路由都能打开画板、静态资源 200、健康检查变 `healthy`、导出/保存可用。
- 两个架构分别 `--platform linux/amd64` / `linux/arm64` 构建与测试。
- 额外许可义务：镜像内新增的 **BusyBox 为 GPL-2.0**，分发时必须提供许可证文本与对应源码获取方式。
- 遥测仍需实测确认：官方自托管文档声称没有分析，但发布分支的 `excalidraw-app/index.html` 在生产条件下加载 `https://scripts.simpleanalyticscdn.com/latest.js`。二者矛盾，必须以**构建出的镜像里的实际 HTML + 浏览器 Network** 为准，不能只凭文档或 `.env.production` 的 `tracking=false` 下结论。若实测存在该脚本，需要像 Drawnix 一样只针对编译产物做最小补丁。
- 只部署静态前端不等于具备实时协作、云端保存等能力，商店文案不得承诺这些。
