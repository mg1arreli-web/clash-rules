// Clash Verge Rev 全局/单配置远程覆写脚本（单一 GitHub 源动态同步）
// 仓库：https://github.com/mg1arreli-web/clash-rules
// 所有规则集（自定义规则 + 上游打包合集）全部由本仓库统一托管，客户端无需维护任何本地规则列表。

const REPO = "https://fastly.jsdelivr.net/gh/mg1arreli-web/clash-rules@main";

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
      rules.push(`IP-CIDR,${p.server}/32,DIRECT,no-resolve`);
    }
  }
  return rules;
}

function main(config, profileName) {
  const proxyGroup = detectProxyGroup(config);
  const proxyServerDirectRules = collectProxyServerCidrs(config);

  // 确保 PROCESS-NAME 规则（OneDrive / Steam / Logitech / Antigravity 遥测拦截）在所有客户端稳定生效
  config["find-process-mode"] = "always";

  config["rule-providers"] = {
    "gh-reject": {
      type: "http",
      behavior: "classical",
      url: `${REPO}/rules/reject.yaml`,
      path: "./ruleset/gh-reject.yaml",
      interval: 3600,
    },
    "gh-reject-domain": {
      type: "http",
      behavior: "domain",
      url: `${REPO}/bundle/reject-domain.yaml`,
      path: "./ruleset/gh-reject-domain.yaml",
      interval: 86400,
    },
    "gh-proxy": {
      type: "http",
      behavior: "classical",
      url: `${REPO}/rules/proxy.yaml`,
      path: "./ruleset/gh-proxy.yaml",
      interval: 3600,
    },
    "gh-direct": {
      type: "http",
      behavior: "classical",
      url: `${REPO}/rules/direct.yaml`,
      path: "./ruleset/gh-direct.yaml",
      interval: 3600,
    },
    "gh-proxy-domain": {
      type: "http",
      behavior: "domain",
      url: `${REPO}/bundle/proxy-domain.yaml`,
      path: "./ruleset/gh-proxy-domain.yaml",
      interval: 86400,
    },
    "gh-direct-domain": {
      type: "http",
      behavior: "domain",
      url: `${REPO}/bundle/direct-domain.yaml`,
      path: "./ruleset/gh-direct-domain.yaml",
      interval: 86400,
    },
    "gh-cn-ip": {
      type: "http",
      behavior: "ipcidr",
      url: `${REPO}/bundle/cn-ip.yaml`,
      path: "./ruleset/gh-cn-ip.yaml",
      interval: 86400,
    },
  };

  config.rules = [
    ...proxyServerDirectRules,
    "RULE-SET,gh-reject,REJECT",
    "RULE-SET,gh-reject-domain,REJECT",
    "RULE-SET,gh-proxy," + proxyGroup,
    "RULE-SET,gh-direct,DIRECT",
    "RULE-SET,gh-proxy-domain," + proxyGroup,
    "RULE-SET,gh-direct-domain,DIRECT",
    "RULE-SET,gh-cn-ip,DIRECT",
    "GEOIP,LAN,DIRECT,no-resolve",
    "GEOIP,CN,DIRECT",
    "MATCH," + proxyGroup,
  ];

  return config;
}
