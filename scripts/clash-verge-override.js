// Clash Verge Rev 全局/单配置覆写脚本（动态同步统一规则）
// 托管仓库：https://github.com/mg1arreli-web/clash-rules
// 用法：在 Clash Verge Rev 中作为 Remote Script（全局扩展脚本或配置扩展脚本）订阅，
// 会保留每个配置原有的 proxies / proxy-groups，仅统一注入 rule-providers 与 rules 顺序。

const REPO_CDN = "https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main";
const LOYALSOLDIER_CDN = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release";

function detectProxyGroup(config) {
  const groups = Array.isArray(config["proxy-groups"]) ? config["proxy-groups"] : [];
  const preferredNames = ["🚀 节点选择", "节点选择", "PROXY", "Proxy"];
  for (const name of preferredNames) {
    if (groups.some((g) => g && g.name === name)) return name;
  }
  const firstSelect = groups.find((g) => g && g.type === "select");
  if (firstSelect && firstSelect.name) return firstSelect.name;
  if (groups[0] && groups[0].name) return groups[0].name;
  return "PROXY";
}

function collectProxyServerCidrs(config) {
  const proxies = Array.isArray(config.proxies) ? config.proxies : [];
  const ipv4Re = /^(?:\d{1,3}\.){3}\d{1,3}$/;
  const seen = new Set();
  const rules = [];
  for (const p of proxies) {
    if (p && typeof p.server === "string" && ipv4Re.test(p.server) && !seen.has(p.server)) {
      seen.add(p.server);
      // 防止 VPS 自身 IP 的回环流量误入代理
      rules.push(`IP-CIDR,${p.server}/32,DIRECT,no-resolve`);
    }
  }
  return rules;
}

function main(config, profileName) {
  const proxyGroup = detectProxyGroup(config);
  const proxyServerDirectRules = collectProxyServerCidrs(config);

  config["rule-providers"] = {
    // 个人动态规则库（每小时自动拉取更新，不含任何敏感凭据）
    "custom-reject": {
      type: "http",
      behavior: "classical",
      url: `${REPO_CDN}/rules/reject.yaml`,
      path: "./ruleset/custom-reject.yaml",
      interval: 3600,
    },
    "custom-proxy": {
      type: "http",
      behavior: "classical",
      url: `${REPO_CDN}/rules/proxy.yaml`,
      path: "./ruleset/custom-proxy.yaml",
      interval: 3600,
    },
    "custom-direct": {
      type: "http",
      behavior: "classical",
      url: `${REPO_CDN}/rules/direct.yaml`,
      path: "./ruleset/custom-direct.yaml",
      interval: 3600,
    },

    // 上游公共基础规则集（每日自动更新）
    reject: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/reject.txt`,
      path: "./ruleset/reject.yaml",
      interval: 86400,
    },
    icloud: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/icloud.txt`,
      path: "./ruleset/icloud.yaml",
      interval: 86400,
    },
    apple: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/apple.txt`,
      path: "./ruleset/apple.yaml",
      interval: 86400,
    },
    google: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/google.txt`,
      path: "./ruleset/google.yaml",
      interval: 86400,
    },
    proxy: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/proxy.txt`,
      path: "./ruleset/proxy.yaml",
      interval: 86400,
    },
    direct: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/direct.txt`,
      path: "./ruleset/direct.yaml",
      interval: 86400,
    },
    gfw: {
      type: "http",
      behavior: "domain",
      url: `${LOYALSOLDIER_CDN}/gfw.txt`,
      path: "./ruleset/gfw.yaml",
      interval: 86400,
    },
    lancidr: {
      type: "http",
      behavior: "ipcidr",
      url: `${LOYALSOLDIER_CDN}/lancidr.txt`,
      path: "./ruleset/lancidr.yaml",
      interval: 86400,
    },
    cncidr: {
      type: "http",
      behavior: "ipcidr",
      url: `${LOYALSOLDIER_CDN}/cncidr.txt`,
      path: "./ruleset/cncidr.yaml",
      interval: 86400,
    },
  };

  config.rules = [
    // 0. 防止代理节点自身 IP 回环进入隧道
    ...proxyServerDirectRules,

    // 1. 广告与 Bilibili PCDN/STUN 拦截
    "RULE-SET,reject,REJECT",
    "RULE-SET,custom-reject,REJECT",

    // 2. 高优先级代理（GitHub、Google/Antigravity、AI 服务）优先于 Microsoft/Direct
    "RULE-SET,custom-proxy," + proxyGroup,
    "GEOSITE,github," + proxyGroup,

    // 3. 大流量业务强制直连（Steam、Microsoft/OneDrive、Logitech、国内漏网域名、局域网/Tailscale）
    "RULE-SET,custom-direct,DIRECT",
    "GEOSITE,microsoft,DIRECT",
    "RULE-SET,icloud,DIRECT",
    "RULE-SET,apple,DIRECT",

    // 4. Google / GFW / 通用海外代理
    "RULE-SET,google," + proxyGroup,
    "RULE-SET,gfw," + proxyGroup,
    "RULE-SET,proxy," + proxyGroup,

    // 5. 国内域名与国内 IP 动态直连（Loyalsoldier 每日更新 + 本地 GeoSite/GeoIP 双兜底）
    "RULE-SET,direct,DIRECT",
    "GEOSITE,cn,DIRECT",
    "RULE-SET,lancidr,DIRECT,no-resolve",
    "RULE-SET,cncidr,DIRECT",
    "GEOIP,LAN,DIRECT,no-resolve",
    "GEOIP,CN,DIRECT",

    // 6. 兜底
    "MATCH," + proxyGroup,
  ];

  return config;
}
