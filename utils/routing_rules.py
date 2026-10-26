"""Data structures and config translators for Per-App & Domain Routing.

Supports rules matching:
- Applications / process names (e.g. 'telegram-desktop', 'chrome.exe')
- Domains / websites (e.g. 'youtube.com', '*.notion.so')
- IP addresses / subnets (e.g. '1.1.1.1', '10.0.0.0/8')

Actions supported:
- 'direct': bypass proxy (route directly)
- 'proxy': route through proxy
- 'block': reject / blackhole traffic
"""

import ipaddress
import re
import sys
import uuid
from dataclasses import dataclass, asdict
from typing import Any


RULE_TYPE_APP = "app"
RULE_TYPE_DOMAIN = "domain"
RULE_TYPE_IP = "ip"

ACTION_DIRECT = "direct"
ACTION_PROXY = "proxy"
ACTION_BLOCK = "block"

VALID_TYPES = (RULE_TYPE_APP, RULE_TYPE_DOMAIN, RULE_TYPE_IP)
VALID_ACTIONS = (ACTION_DIRECT, ACTION_PROXY, ACTION_BLOCK)


@dataclass
class RoutingRule:
    id: str
    target_type: str  # "app" | "domain" | "ip"
    value: str
    name: str = ""
    action: str = ACTION_DIRECT
    enabled: bool = True

    def __post_init__(self):
        if not self.id:
            self.id = uuid.uuid4().hex[:8]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "RoutingRule":
        rule_id = str(data.get("id") or uuid.uuid4().hex[:8])
        target_type = str(data.get("target_type") or RULE_TYPE_APP).strip().lower()
        if target_type not in VALID_TYPES:
            target_type = RULE_TYPE_APP
        value = str(data.get("value") or "").strip()
        name = str(data.get("name") or "").strip()
        action = str(data.get("action") or ACTION_DIRECT).strip().lower()
        if action not in VALID_ACTIONS:
            action = ACTION_DIRECT
        enabled = bool(data.get("enabled", True))
        return cls(
            id=rule_id,
            target_type=target_type,
            value=value,
            name=name,
            action=action,
            enabled=enabled,
        )


def validate_rule_value(target_type: str, value: str) -> tuple[bool, str]:
    """Validate *value* for given *target_type*. Return (is_valid, error_msg)."""
    val = (value or "").strip()
    if not val:
        return False, "Value cannot be empty"

    if target_type == RULE_TYPE_APP:
        # Process name: reject dangerous path traversal or empty
        clean = val.replace("\\", "/").split("/")[-1].strip()
        if not clean:
            return False, "Invalid process name"
        return True, ""

    if target_type == RULE_TYPE_DOMAIN:
        # Strip scheme or paths if user pasted a full URL
        clean = val
        if "://" in clean:
            clean = clean.split("://", 1)[1]
        clean = clean.split("/", 1)[0].split(":", 1)[0].strip().lower()
        if clean.startswith("*."):
            clean = clean[2:]
        if not clean or "." not in clean:
            return False, "Domain must contain at least one dot (e.g. example.com)"
        return True, ""

    if target_type == RULE_TYPE_IP:
        clean = val.split("/", 1)[0].strip()
        try:
            ipaddress.ip_address(clean)
            if "/" in val:
                ipaddress.ip_network(val, strict=False)
            return True, ""
        except ValueError as e:
            return False, f"Invalid IP/CIDR: {e}"

    return False, f"Unknown rule type: {target_type}"


def clean_rule_value(target_type: str, value: str) -> str:
    """Normalize rule value based on its type."""
    val = (value or "").strip()
    if target_type == RULE_TYPE_APP:
        # Extract filename only
        return val.replace("\\", "/").split("/")[-1].strip()
    elif target_type == RULE_TYPE_DOMAIN:
        if "://" in val:
            val = val.split("://", 1)[1]
        val = val.split("/", 1)[0].split(":", 1)[0].strip().lower()
        return val
    elif target_type == RULE_TYPE_IP:
        return val.strip()
    return val


def load_routing_rules(settings: dict[str, Any]) -> list[RoutingRule]:
    """Load and deserialize routing rules from settings dict."""
    raw = settings.get("routing_rules") or []
    rules = []
    seen_ids: set[str] = set()
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, dict):
                rule = RoutingRule.from_dict(item)
                if not rule.id or rule.id in seen_ids:
                    rule.id = uuid.uuid4().hex[:8]
                seen_ids.add(rule.id)
                rules.append(rule)
    return rules


def save_routing_rules(settings: dict[str, Any], rules: list[RoutingRule | dict]) -> None:
    """Serialize and save routing rules into settings dict."""
    serialized = []
    for r in rules:
        if isinstance(r, RoutingRule):
            serialized.append(r.to_dict())
        elif isinstance(r, dict):
            serialized.append(RoutingRule.from_dict(r).to_dict())
    settings["routing_rules"] = serialized


def build_singbox_rules(rules: list[RoutingRule | dict], tun_mode: bool = True) -> list[dict[str, Any]]:
    """Build sing-box 1.14 route rule dicts from routing rules."""
    out_rules: list[dict[str, Any]] = []
    for r in rules:
        rule = r if isinstance(r, RoutingRule) else RoutingRule.from_dict(r)
        if not rule.enabled or not rule.value:
            continue

        val = clean_rule_value(rule.target_type, rule.value)
        if not val:
            continue

        action_dict: dict[str, Any] = {}
        if rule.action == ACTION_BLOCK:
            action_dict["action"] = "reject"
        else:
            action_dict["action"] = "route"
            action_dict["outbound"] = "direct" if rule.action == ACTION_DIRECT else "proxy"

        if rule.target_type == RULE_TYPE_APP:
            # Process matching in sing-box
            procs = [val]
            if sys.platform.startswith("win"):
                if not val.lower().endswith(".exe"):
                    procs.append(f"{val}.exe")
            rule_entry = {"process_name": procs, **action_dict}
            out_rules.append(rule_entry)

        elif rule.target_type == RULE_TYPE_DOMAIN:
            if val.startswith("*."):
                rule_entry = {"domain_suffix": [val[2:]], **action_dict}
            else:
                rule_entry = {"domain": [val], "domain_suffix": [f".{val}"], **action_dict}
            out_rules.append(rule_entry)

        elif rule.target_type == RULE_TYPE_IP:
            cidr = val if "/" in val else (f"{val}/32" if ":" not in val else f"{val}/128")
            rule_entry = {"ip_cidr": [cidr], **action_dict}
            out_rules.append(rule_entry)

    return out_rules


def build_xray_rules(rules: list[RoutingRule | dict]) -> list[dict[str, Any]]:
    """Build Xray routing rules for domains and IPs."""
    out_rules: list[dict[str, Any]] = []
    for r in rules:
        rule = r if isinstance(r, RoutingRule) else RoutingRule.from_dict(r)
        if not rule.enabled or not rule.value:
            continue

        val = clean_rule_value(rule.target_type, rule.value)
        if not val:
            continue

        outbound_tag = "direct" if rule.action == ACTION_DIRECT else (
            "proxy" if rule.action == ACTION_PROXY else "blocked"
        )

        if rule.target_type == RULE_TYPE_DOMAIN:
            domain_val = val[2:] if val.startswith("*.") else val
            out_rules.append({
                "type": "field",
                "domain": [f"domain:{domain_val}"],
                "outboundTag": outbound_tag,
            })
        elif rule.target_type == RULE_TYPE_IP:
            out_rules.append({
                "type": "field",
                "ip": [val],
                "outboundTag": outbound_tag,
            })

    return out_rules
