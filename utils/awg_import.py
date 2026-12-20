"""Adapt a validated local AmneziaWG config to the existing manual server store."""
from hashlib import sha256

from .awg_profile import parse_awg_profile
from .server_model import ProxyProtocol, Server, is_private_host


def server_from_awg(text: str, name: str = "") -> Server:
    profile = parse_awg_profile(text)
    config = profile.to_conf()
    identity = sha256(config.encode("utf-8")).hexdigest()
    label = name or profile.name or profile.host
    label = "".join(c for c in label[:128] if c.isprintable()).strip() or profile.host
    return Server(key=f"awg:{identity}", name=label, host=profile.host, port=profile.port,
                  protocol=ProxyProtocol.AMNEZIAWG, awg_config=config, lock_export=True,
                  method="", transport="udp", is_private=is_private_host(profile.host))
