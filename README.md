# clash-rules

个人多设备 Clash / Mihomo **单一源**动态分流规则仓库（公开仓库，严禁提交任何节点 IP、密码、UUID 或密钥）。

所有规则（个人规则 + 每日自动同步的 Loyalsoldier 公共规则合集）均集中打包在本仓库中；本地 Clash 配置文件不再维护任何域名或第三方规则集列表。

## 仓库结构

| 路径 | 类型 | 内容 | 自动更新 |
|---|---|---|---|
| `rules/reject.yaml` | `classical` | Bilibili P2P/STUN/PCDN 拦截 + **Antigravity Clearcut 遥测拦截（按进程精准拦截 `play.googleapis.com`）** | 客户端每小时拉取 |
| `rules/proxy.yaml` | `classical` | 高优先级代理（GitHub、Google/Antigravity、OpenAI/Claude） | 客户端每小时拉取 |
| `rules/direct.yaml` | `classical` | 大流量直连（Steam、Microsoft/OneDrive/SharePoint/`.microsoft`/Skype/Xbox、Logitech/Razer、NVIDIA/AMD 驱动更新、国内漏网域名、局域网与 Tailscale 网段） | 客户端每小时拉取 |
| `bundle/reject-domain.yaml` | `domain` | 上游广告/追踪拦截域名合集 | GitHub Actions 每日 04:00 自动更新 |
| `bundle/direct-domain.yaml` | `domain` | iCloud + Apple + 国内直连域名合集 | GitHub Actions 每日 04:00 自动更新 |
| `bundle/proxy-domain.yaml` | `domain` | Google + GFW + 海外代理域名合集（自动剔除 Steam/Microsoft/Logitech/Apple） | GitHub Actions 每日 04:00 自动更新 |
| `bundle/cn-ip.yaml` | `ipcidr` | 局域网 + 中国大陆 IP CIDR 合集 | GitHub Actions 每日 04:00 自动更新 |
| `scripts/clash-verge-override.js` | Script | Clash Verge Rev 单链接远程扩展脚本（自动接管任意配置的 `rule-providers` 与 `rules`） | 一键动态订阅 |
| `shadowrocket/shadowrocket.conf` | `.conf` | Shadowrocket 完整自动更新配置（同源规则 + iOS 轻量内存适配，不含节点密钥） | 每日 04:00 自动构建，小火箭远程配置同步 |
| `shadowrocket/patch.sgmodule` | `.sgmodule` | Shadowrocket 轻量补丁模块（保留原有配置，仅叠加直连/代理/拦截补丁） | 小火箭模块同步 |

## 新设备 1 分钟接入

### Clash Verge Rev（Windows / macOS）
- **方式 A（推荐，单链接接管）**：在 Clash Verge Rev 新建 **Remote Script**，填入：
  ```
  https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/scripts/clash-verge-override.js
  ```
  启用后自动接管所有规则，保留本地节点与密钥不动。
- **方式 B（纯 YAML 配置）**：参考 `templates/SanJose-Fallback.template.yaml`，仅保留极简的 7 行 `gh-*` 规则集引用，全部指向本仓库。

### Shadowrocket（iOS / iPadOS）
- **方式 A（推荐，完整自动更新配置）**：打开 Shadowrocket →「配置」→「远程文件」→ 右上角「+」，粘贴：
  ```
  https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/shadowrocket/shadowrocket.conf
  ```
  下载后点击该文件 →「使用配置」，并在「设置」→「订阅 / 配置」开启后台自动更新（并将首页「全局路由」保持为「配置」）。
- **方式 B（仅叠加补丁，不替换原配置）**：打开 Shadowrocket →「配置」→「模块」→ 右上角「+」，粘贴：
  ```
  https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/shadowrocket/patch.sgmodule
  ```
