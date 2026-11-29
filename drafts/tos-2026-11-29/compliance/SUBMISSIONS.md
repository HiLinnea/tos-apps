# 提交流水（2026-11-29）

平台：TerraMaster Developer Platform（开发者 127 / Linnea）。包资源：[Release tos-2026-11-29](https://github.com/HiLinnea/tos-apps/releases/tag/tos-2026-11-29)。

## 已提交并进入审核（status=0 reviewing）

| 应用 ID | 平台 | 版本 | App UUID | Version UUID | 包资源 |
| --- | --- | --- | --- | --- | --- |
| linnea-homebox | x86_64 | 0.27.1 | `813227fb-b4cc-4a8e-892f-ad7df2f8dbf8` | `34c41e89-ee43-407a-80ba-9f3f9f270742` | homebox… `linnea-homebox.tar.gz` |
| homebox-arm | aarch64 | 0.27.1 | `65b2f496-83ea-455a-8371-4a22073617f7` | `3a0084b0-f60f-4f4d-90b2-2238e59cd144` | `homebox-arm.tar.gz` |
| filecodebox | x86_64 | 2.9.0 | `41e8a91d-91b8-4360-bbe3-1067ea558fa5` | `0f572887-5533-4faf-a4a8-59fa74e0aebd` | `filecodebox.tar.gz` |
| filecodebox-arm | aarch64 | 2.9.0 | `f9992c84-a7ed-45ce-96da-325fc014c01a` | `d3e496ad-57ff-4558-8884-545af3d18c5a` | `filecodebox-arm.tar.gz` |
| lobechat | x86_64 | 1.143.3 | `27679468-5cd2-4a76-ba3e-c3467110bd88` | `d528bdfa-8044-4c5a-9e5c-f51c48332b66` | `lobechat.tar.gz` |
| lobechat-arm | aarch64 | 1.143.3 | `ad9b7a7c-0f5d-49c6-8b79-6565c22b8141` | `f04bf7aa-1b70-4b70-80a4-8bfc118facb9` | `lobechat-arm.tar.gz` |

每个版本都先跑完平台的自动校验（`all_status=2 passed`）才确认，解析结果里的 `app_desc`、`version`、`platform`、`file_hash` 与实际归档一致。

## 应用 ID 说明

- `homebox` 已被其他开发者占用（HTTP 409 / code 300604），按回退方案注册为 **`linnea-homebox`**。应用 ID 创建后不能修改，所以包内 `config.ini` 的 `id`、容器名、图标路径都用这个新 ID。
- 平台一个应用只能有一个 `platform`，因此 ARM 版是**独立应用**：`homebox-arm`、`filecodebox-arm`、`lobechat-arm`，包内 `config.ini` 的 `id` 与 `platform=aarch64` 对应一致。

## 已知风险（未解决，如实记录）

1. **aarch64 三个版本未经任何实机验证**，是按用户指示直接提交的。平台审核标准第 16 章要求"x86_64 / aarch64 双架构分别测试通过"，人工测试环节很可能因此退回。
2. **x86_64 三个版本同样没有在真实 TOS 上跑过**（本机无 Docker、无 NAS）。自动校验只覆盖包结构/元数据，不覆盖启动。
3. FileCodeBox 以 `1000:1000` 运行属未实测配置；上游镜像默认 root，若挂载目录不可写会启动失败。
4. Homebox 的 pepper 初始化脚本只有静态断言，动态行为未执行。
5. 为修正语言文件被 JSON 引号污染的问题（平台上 `app_desc` 会带前导引号），`linnea-homebox`、`filecodebox`、`filecodebox-arm`、`lobechat`、`lobechat-arm` 各有一次 **withdraw + 重新提交**；旧版本记录为 status=4 withdrawn，不是被拒。
6. NapCat 未提交：`mlikiowa/napcat-docker:v4.18.42` 已 404，上游项目宣告结束。Jellyfin 未重新提交（此前按用户要求撤回）。

## 复核命令

```sh
python .tdp/tdp.py versions <app_uuid>
python .tdp/tdp.py version <app_uuid> <version_uuid>
python .tdp/tdp.py reviews <app_uuid> <version_uuid>
```
