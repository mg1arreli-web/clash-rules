#!/usr/bin/env python3
"""
Pack all upstream Loyalsoldier rulesets into unified bundles inside this GitHub repo,
so Clash clients ONLY subscribe to mg1arreli-web/clash-rules without listing external URLs
or duplicating domain rules locally.
"""

import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLE_DIR = os.path.join(ROOT, "bundle")
SR_DIR = os.path.join(ROOT, "shadowrocket")
os.makedirs(BUNDLE_DIR, exist_ok=True)
os.makedirs(SR_DIR, exist_ok=True)

UPSTREAM = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release"
SR_ALLOWED_PREFIXES = ("DOMAIN,", "DOMAIN-SUFFIX,", "DOMAIN-KEYWORD,", "IP-CIDR,", "IP-CIDR6,")


def fetch_payload(filename: str) -> list[str]:
    url = f"{UPSTREAM}/{filename}"
    req = urllib.request.Request(url, headers={"User-Agent": "clash-rules-builder"})
    with urllib.request.urlopen(req, timeout=30) as r:
        lines = r.read().decode("utf-8", errors="replace").splitlines()
    items = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("- "):
            val = s[2:].strip().strip("'\"")
            if val:
                items.append(val)
    return items


def write_yaml(out_path: str, header: str, items: list[str]):
    # Stable deduplicated output
    seen = set()
    uniq = []
    for it in items:
        if it not in seen:
            seen.add(it)
            uniq.append(it)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {header}\n")
        f.write(f"# Total entries: {len(uniq)}\n")
        f.write("payload:\n")
        for it in uniq:
            f.write(f"  - '{it}'\n")
    print(f"Wrote {os.path.relpath(out_path, ROOT)}: {len(uniq)} entries ({os.path.getsize(out_path)/1024:.1f} KB)")


def read_local_yaml_payload(rel_path: str) -> list[str]:
    full = os.path.join(ROOT, rel_path)
    items = []
    with open(full, "r", encoding="utf-8") as f:
        for ln in f:
            s = ln.strip()
            if s.startswith("- "):
                val = s[2:].strip().strip("'\"")
                if val:
                    items.append(val)
    return items


def write_plain_list(out_path: str, header: str, items: list[str]):
    seen = set()
    uniq = []
    for it in items:
        if it and it not in seen:
            seen.add(it)
            uniq.append(it)
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(f"# {header}\n")
        f.write(f"# Total entries: {len(uniq)}\n")
        for it in uniq:
            f.write(f"{it}\n")
    print(f"Wrote {os.path.relpath(out_path, ROOT)}: {len(uniq)} entries ({os.path.getsize(out_path)/1024:.1f} KB)")


def filter_sr_classical(items: list[str]) -> list[str]:
    out = []
    for it in items:
        if it.startswith(SR_ALLOWED_PREFIXES):
            out.append(it)
    return out


def to_domain_set(items: list[str]) -> list[str]:
    out = []
    for raw in items:
        d = raw.strip()
        if not d or "*" in d:
            continue
        if d.startswith("+."):
            out.append("." + d[2:])
        else:
            out.append(d)
    return out


def to_ip_cidr_rules(items: list[str]) -> list[str]:
    out = []
    for raw in items:
        c = raw.strip()
        if not c:
            continue
        if ":" in c:
            out.append(f"IP-CIDR6,{c}")
        else:
            out.append(f"IP-CIDR,{c}")
    return out


def main():
    print("Fetching upstream Loyalsoldier rulesets...")
    reject = fetch_payload("reject.txt")
    icloud = fetch_payload("icloud.txt")
    apple = fetch_payload("apple.txt")
    direct = fetch_payload("direct.txt")
    google = fetch_payload("google.txt")
    gfw = fetch_payload("gfw.txt")
    proxy = fetch_payload("proxy.txt")
    lancidr = fetch_payload("lancidr.txt")
    cncidr = fetch_payload("cncidr.txt")

    # Strip apple/icloud/microsoft/onedrive/steam/logitech/razer/skype/gpu-driver/cn-cdn from proxy-domain so direct always wins cleanly
    direct_force_keywords = (
        "steam", "valvesoftware", "blizzard", "battle.net",
        "onedrive", "sharepoint", "microsoftpersonalcontent", "1drv.", "skydrive",
        "microsoft.com", "cloud.microsoft", "microsoftonline.com", "microsoftapp.net",
        "windows.com", "windowsupdate.com", "office.com", "office365.com", "officeppe.com",
        "live.com", "xbox", "gamepass.com", "bing.com", "bing.net", "msn.com",
        "msftconnecttest", "skype.com", "skypeassets.com", "exp-tas.com",
        "logitech", "logi.com", "razer.com", "razerzone.com", "razerapi.com",
        "download.nvidia.com", "nvidia.cn", "drivers.amd.com", "amd.com.cn",
        "douyinstatic.com", "idouyinvod.com", "byteeffecttos.com", "bytegecko.com",
        "alipayobjects.com", "ndcpp.com", "wmzfylgdsz.com",
        "icloud.com", "apple.com", "mzstatic.com",
    )
    apple_icloud_set = set(icloud) | set(apple)

    def should_exclude_from_proxy(dom: str) -> bool:
        d = dom.lower()
        if dom in apple_icloud_set:
            return True
        if "github" in d:
            return False
        return any(k in d for k in direct_force_keywords)

    proxy_merged = [d for d in (google + gfw + proxy) if not should_exclude_from_proxy(d)]

    write_yaml(
        os.path.join(BUNDLE_DIR, "reject-domain.yaml"),
        "Unified ad/tracker REJECT domain bundle (Loyalsoldier reject)",
        reject,
    )
    write_yaml(
        os.path.join(BUNDLE_DIR, "direct-domain.yaml"),
        "Unified DIRECT domain bundle (Loyalsoldier icloud + apple + direct)",
        icloud + apple + direct,
    )
    write_yaml(
        os.path.join(BUNDLE_DIR, "proxy-domain.yaml"),
        "Unified PROXY domain bundle (Loyalsoldier google + gfw + proxy, excluding Steam/Microsoft/Logitech/Apple)",
        proxy_merged,
    )
    write_yaml(
        os.path.join(BUNDLE_DIR, "cn-ip.yaml"),
        "Unified LAN + China IP CIDR bundle (Loyalsoldier lancidr + cncidr)",
        lancidr + cncidr,
    )

    # ------------------------------------------------------------------
    # Shadowrocket (iOS) auto-synced rule lists & lightweight domain sets
    # Compiled from the exact same rules/*.yaml + compact upstream lists
    # to stay comfortably within iOS Network Extension memory limits.
    # ------------------------------------------------------------------
    sr_reject = filter_sr_classical(read_local_yaml_payload("rules/reject.yaml"))
    sr_proxy = filter_sr_classical(read_local_yaml_payload("rules/proxy.yaml"))
    sr_direct = filter_sr_classical(read_local_yaml_payload("rules/direct.yaml"))
    sr_apple_direct = to_domain_set(icloud + apple)
    sr_proxy_domains = to_domain_set([d for d in (google + gfw) if not should_exclude_from_proxy(d)])
    sr_cn_ip = to_ip_cidr_rules(cncidr)

    write_plain_list(
        os.path.join(SR_DIR, "reject.list"),
        "Shadowrocket REJECT rules (synced from rules/reject.yaml; excludes desktop PROCESS-NAME/AND/REGEX)",
        sr_reject,
    )
    write_plain_list(
        os.path.join(SR_DIR, "proxy.list"),
        "Shadowrocket high-priority PROXY rules (synced from rules/proxy.yaml)",
        sr_proxy,
    )
    write_plain_list(
        os.path.join(SR_DIR, "direct.list"),
        "Shadowrocket DIRECT rules (synced from rules/direct.yaml; excludes desktop PROCESS-NAME)",
        sr_direct,
    )
    write_plain_list(
        os.path.join(SR_DIR, "apple-direct.txt"),
        "Shadowrocket DOMAIN-SET for Apple & iCloud direct routing (Loyalsoldier icloud + apple)",
        sr_apple_direct,
    )
    write_plain_list(
        os.path.join(SR_DIR, "proxy-domains.txt"),
        "Shadowrocket lightweight DOMAIN-SET for Google + GFW (excluding Steam/Microsoft/Logitech/Razer/Apple)",
        sr_proxy_domains,
    )
    write_plain_list(
        os.path.join(SR_DIR, "cn-ip.list"),
        "Shadowrocket China IP CIDR rules (Loyalsoldier cncidr; no 'no-resolve' so CN domains match by IP)",
        sr_cn_ip,
    )


if __name__ == "__main__":
    main()
