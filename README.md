# clash-rules

个人多设备 Clash / Mihomo 统一分流规则库（公开仓库，**严禁提交任何节点 IP、密码、UUID 或密钥**）。

## 目录结构

| 文件 | 用途 | 同步频率 |
|---|---|---|
| `rules/reject.yaml` | 拦截规则（Bilibili P2P / STUN / PCDN / MCDN） | 每小时（`interval: 3600`） |
| `rules/proxy.yaml` | 高优先级代理（GitHub、Google / Antigravity、AI 服务） | 每小时（`interval: 3600`） |
| `rules/direct.yaml` | 大流量强制直连（Steam、Microsoft / OneDrive / SharePoint、Logitech G HUB、国内常见漏网域名、局域网与 Tailscale 网段） | 每小时（`interval: 3600`） |
| `scripts/clash-verge-override.js` | Clash Verge Rev 远程扩展脚本，一键统一接管任意配置的 `rule-providers` 与 `rules` | 自动更新 |
| `templates/SanJose-Fallback.template.yaml` | 脱敏配置模板（不含任何凭据） | 参考模板 |

## 多设备动态同步方式（任选其一）

### 方式一：在 Profile 中使用 `rule-providers` 动态拉取（推荐，节点凭据只留本地）
直接在本地 Clash 配置的 `rule-providers` 中引用以下 3 个公开地址（搭配 Loyalsoldier 的 `cncidr` / `lancidr` / `direct` / `gfw` / `proxy` / `google` / `apple` / `icloud` / `reject`）：

- `https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/rules/reject.yaml`
- `https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/rules/proxy.yaml`
- `https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/rules/direct.yaml`

后续只需修改本仓库 `rules/*.yaml` 并 `git push`，所有设备每小时自动拉取生效（或在客户端点击“更新规则集”立即生效）。

### 方式二：Clash Verge Rev 一键远程脚本覆写（最适合直接套在现有多套订阅上）
1. 打开 Clash Verge Rev → **订阅** → 新建 **Remote Script**（或在“全局扩展脚本”中引入）
2. 订阅地址填：
   ```
   https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main/scripts/clash-verge-override.js
   ```
3. 勾选启用后，无论当前切到自建 VPS 还是机场订阅，都会自动应用统一的 Steam / Microsoft / OneDrive / Logitech / 国内 IP 直连规则，同时保留各自原有的节点与密钥。
