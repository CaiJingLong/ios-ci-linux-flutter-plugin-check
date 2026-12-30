"""Validate only genuine thin native relocatable Mach-O objects."""
import hashlib
import struct
from config import MACHO_CPU, MACHO_PLATFORM, MACHO_MINIMUM_OS, TARGET_ARCH, MINIMUM_OS, PLATFORM_LABEL, TARGET_ENVIRONMENT

def macho(path):
    data = path.read_bytes()
    if len(data) < 32:
        raise ValueError("Truncated Mach-O header")
    magic, cpu, subtype, kind, n, size, flags, reserved = struct.unpack_from("<8I", data)
    if (magic,cpu,kind) != (0xfeedfacf,MACHO_CPU,1):
        raise ValueError(f"Expected {TARGET_ARCH} MH_OBJECT Mach-O, got cpu {cpu:#x}")
    if size > len(data)-32 or n > size//8:
        raise ValueError("Invalid Mach-O load command region")
    offset = 32
    versions = []
    for _ in range(n):
        if offset+8 > 32+size:
            raise ValueError("Truncated load command")
        cmd, sz = struct.unpack_from("<II", data, offset)
        if sz < 8 or offset+sz > 32+size:
            raise ValueError("Invalid Mach-O load command")
        if cmd == 0x32:
            if sz < 24:
                raise ValueError("Truncated LC_BUILD_VERSION")
            _, _, plat, minos, sdk, tools = struct.unpack_from("<6I", data, offset)
            versions.append((plat,minos))
        offset += sz
    if offset != 32+size:
        raise ValueError("Invalid Mach-O load command length")
    if versions != [(MACHO_PLATFORM,MACHO_MINIMUM_OS)]:
        raise ValueError(f"Expected one {PLATFORM_LABEL} {MINIMUM_OS} LC_BUILD_VERSION, got {versions}")
    return {"platform":PLATFORM_LABEL, "platform_number":MACHO_PLATFORM,
            "cpu":TARGET_ARCH, "cpu_type":cpu, "target_environment":TARGET_ENVIRONMENT, "filetype":"MH_OBJECT",
            "minimum_os":MINIMUM_OS, "sha256":hashlib.sha256(data).hexdigest(), "bytes":len(data)}
