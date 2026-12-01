import json
import subprocess
from urllib.parse import urlsplit

from notebook.app import JupyterNotebookApp


def show_connection_urls(server):
    """保留 Jupyter 登录链接的路径和 token，只换成客户端可达的地址。"""
    url = urlsplit(server.local_url)
    try:
        output = subprocess.check_output(
            ["ip", "-j", "-d", "-4", "addr", "show", "up", "scope", "global"],
            text=True,
        )
        interfaces = json.loads(output)
    except (OSError, subprocess.CalledProcessError, ValueError):
        print("无法读取网卡地址。请把本机登录链接中的 127.0.0.1 换成 pro-ai 的 LAN 或 VPN 地址。", flush=True)
        return

    addresses = {"LAN": [], "VPN": []}
    for interface in interfaces:
        kind = interface.get("linkinfo", {}).get("info_kind")
        if kind in {"wireguard", "tun"}:
            network = "VPN"
        elif kind is None and interface.get("link_type") == "ether":
            network = "LAN"
        else:
            continue
        addresses[network].extend(addr["local"] for addr in interface["addr_info"])

    for network, instruction in [("LAN", "连入同一局域网后"), ("VPN", "连上 VPN 后")]:
        for address in addresses[network]:
            link = url._replace(netloc=f"{address}:{server.port}").geturl()
            print(f"{network}：{instruction}，在浏览器打开 {link}", flush=True)
        if not addresses[network]:
            print(f"{network}：未检测到对应接口的 IPv4 地址。", flush=True)


if __name__ == "__main__":
    server = JupyterNotebookApp.initialize_server(argv=["--no-browser", "--ip=0.0.0.0"])
    server.io_loop.add_callback(show_connection_urls, server)
    server.start()
