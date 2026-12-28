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
os.makedirs(BUNDLE_DIR, exist_ok=True)

UPSTREAM = "https://fastly.jsdelivr.net/gh/Loyalsoldier/clash-rules@release"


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


if __name__ == "__main__":
    main()
