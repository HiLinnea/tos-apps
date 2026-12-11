#!/usr/bin/env python3
"""Record the 2026-12-08 review reports and this round's remediation."""
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
SUB = HERE / "compliance/SUBMISSIONS.md"
README = HERE / "compliance/README.md"
PKG = HERE / "pkg"

SECTION = """## 2026-12-08 首批审核结果与整改

四份官方审核报告（2026-12-08）已收到，结论如下：

| 应用 | 架构 | 结论 | 关键问题 |
| --- | --- | --- | --- |
| Komga | x86_64 | **Under Review（继续审核中）** | 安装并启动成功；9 项为"后续版本改进"，当前无需动作 |
| ntfy | x86_64 | Not Passed | **P3 显示名重复**：平台上已有 4 个同类名字为 "ntfy"（上限 2） |
| ntfy-arm | aarch64 | Not Passed | **F2 启动失败**、C3 缺隐私政策、S6 默认无认证、D16 相对挂载 |
| Audiobookshelf (ARM) | aarch64 | **Rejected（安装失败 F1）** | 安装失败；另有 C4/C7/C8 与若干模板项 |

### 报告揭示的真实缺陷

1. **ntfy 2.38.3 根本无法启动（F2）**。审核日志显示：设置了 `NTFY_ATTACHMENT_CACHE_DIR`
   却没有设置 `NTFY_BASE_URL` 时，ntfy 在配置校验阶段报
   `if attachment-cache-dir is set, base-url must also be set` 并以退出码 1 结束，
   容器反复 Restarting、健康状态 unhealthy，6 次复现一致。我方此前完全没意识到这个约束。
2. **Audiobookshelf 用 `PORT` 改容器端口无效**。镜像文档与官方映射都是容器内 80 端口，
   我上一版把容器端口改成 13378，导致装完访问不到、被判安装失败。
3. **显示名唯一性有平台级上限**：同名应用超过 2 个即触发 P3，与 App ID 无关。

### 本轮已完成的整改

| 项目 | 处理 |
| --- | --- |
| ntfy F2 | compose 增加 `NTFY_BASE_URL=http://${ip}:15853`（审核方建议值），保留附件缓存 |
| ntfy P3 | 显示名改为 `ntfy (Linnea)` / `ntfy ARM (Linnea)`，App ID 不变 |
| ntfy S6 | 描述与说明明确"仅供可信局域网"，并给出反向代理 + `NTFY_AUTH_FILE`/`deny-all` 的 HTTPS 与认证指引 |
| Audiobookshelf F1 | 容器端口恢复镜像默认 80，主机端口 18378，移除 `PORT`；健康检查探测 80 的 `/ping` |
| C3/C4/C7/C8 | 公开隐私政策与第三方接口披露，并在应用说明中给出链接 |
| D16 | 保留 `./` 相对挂载（平台文档推荐形式），说明容器以 1000:1000 运行、平台会把挂载目录 chown 给该用户 |

新增公开文档（稳定地址，不随草稿目录变化）：

- 隐私政策：https://github.com/HiLinnea/tos-apps/blob/main/PRIVACY-POLICY.md
- 第三方接口披露：https://github.com/HiLinnea/tos-apps/blob/main/THIRD-PARTY-APIS.md

### 整改后提交

| 应用 | 新版本 UUID | 新 hash（前 16） |
| --- | --- | --- |
"""


def main():
    rows = json.loads((HERE / "review-fix-submissions.json").read_text(encoding="utf-8"))
    table = "\n".join(
        f"| {r['app_id']} | `{r['version_uuid']}` | `{str(r['hash'])[:16]}` |" for r in rows)
    block = SECTION + table + "\n"

    text = SUB.read_text(encoding="utf-8")
    if "2026-12-08 \u9996\u6279\u5ba1\u6838\u7ed3\u679c" not in text:
        SUB.write_text(text + "\n" + block, encoding="utf-8", newline="\n")
        print("SUBMISSIONS.md updated")

    readme = README.read_text(encoding="utf-8")
    note = (
        "> **2026-12-08 \u9996\u6279\u5ba1\u6838\u53cd\u9988\uff1a** Komga \u5df2\u5b89\u88c5\u5e76\u542f\u52a8\u6210\u529f\uff08\u7ee7\u7eed\u5ba1\u6838\uff09\uff1b"
        "ntfy \u56e0\u663e\u793a\u540d\u91cd\u590d\u4e0e **\u7f3a `NTFY_BASE_URL` \u5bfc\u81f4\u542f\u52a8\u5931\u8d25** \u88ab\u5224 Not Passed\uff1b"
        "Audiobookshelf(ARM) \u56e0\u7528 `PORT` \u6539\u5bb9\u5668\u7aef\u53e3\u800c\u5b89\u88c5\u5931\u8d25\u88ab\u62d2\u3002"
        "\u56db\u4e2a\u5e94\u7528\u5df2\u6309\u62a5\u544a\u6574\u6539\u5e76\u91cd\u63d0\uff0c\u8be6\u60c5\u89c1 [SUBMISSIONS.md](SUBMISSIONS.md)\u3002\n\n"
        "\u9690\u79c1\u653f\u7b56\uff1ahttps://github.com/HiLinnea/tos-apps/blob/main/PRIVACY-POLICY.md \u00b7 "
        "\u7b2c\u4e09\u65b9\u63a5\u53e3\uff1ahttps://github.com/HiLinnea/tos-apps/blob/main/THIRD-PARTY-APIS.md\n\n"
    )
    marker = "## \u5b98\u65b9\u89c4\u5219\u53d8\u66f4\uff082026-12-05 \u590d\u6838\uff09"
    if "2026-12-08 \u9996\u6279\u5ba1\u6838\u53cd\u9988" not in readme and marker in readme:
        readme = readme.replace(marker, note + marker)
        README.write_text(readme, encoding="utf-8", newline="\n")
        print("README.md updated")

    removed = []
    for name in ("ntfy.tar.gz", "ntfy-arm.tar.gz", "linnea-audiobookshelf.tar.gz",
                 "audiobookshelf-arm.tar.gz"):
        path = PKG / name
        if path.is_file():
            path.unlink()
            removed.append(name)
    for directory in sorted(p for p in PKG.iterdir() if p.is_dir()):
        if directory.name in ("ntfy", "ntfy-arm", "linnea-audiobookshelf", "audiobookshelf-arm"):
            for item in directory.iterdir():
                item.unlink()
            directory.rmdir()
            removed.append(directory.name + "/")
    print("removed:", removed)


if __name__ == "__main__":
    main()
