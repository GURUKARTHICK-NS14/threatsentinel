import ipaddress
import json
import uuid


def build(title, url, ips, evidence):
    ips = sorted({str(ipaddress.ip_address(i)) for i in ips})
    signin = "sign-in" in evidence.lower()
    listed = ", ".join(f'"{i}"' for i in ips)
    if signin:
        table, column, field = "AADServicePrincipalSignInLogs", "IPAddress", "ipAddress"
        logsource = "  product: azure\n  service: signinlogs"
    else:
        table, column, field = "CommonSecurityLog", "DestinationIP", "dest_ip"
        logsource = "  category: firewall"
    sigma = "\n".join([
        f"title: {json.dumps('IOC match: ' + title)}",
        f"id: {uuid.uuid5(uuid.NAMESPACE_URL, url)}",
        "status: experimental",
        f"references:\n  - {json.dumps(url)}",
        f"logsource:\n{logsource}",
        f"detection:\n  selection:\n    {field}:",
        *[f"      - '{i}'" for i in ips],
        "  condition: selection",
        "level: medium",
    ])
    return {
        "title": title, "url": url,
        "hypothesis": f"If this activity reached us, {'sign-in' if signin else 'network'} "
                      f"logs will show one of {len(ips)} reported IPs.",
        "sentinel": f"{table}\n| where TimeGenerated > ago(30d)\n| where {column} in ({listed})",
        "splunk": f"index=<your_index> {field} IN ({listed})",
        "sigma": sigma,
    }
