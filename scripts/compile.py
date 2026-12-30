"""Real per-source Clang compile and native Mach-O target verification, never a linker."""
import hashlib
import json
import os
import pathlib
import signal
import struct
import subprocess
import time
from config import (ENGINE, TARGET, TARGET_PLATFORM, IS_MACOS, PLATFORM_LABEL,
                    MACHO_PLATFORM, MACHO_MINIMUM_OS, MINIMUM_OS, DEPLOYMENT_TARGET, TARGET_ARCH, TARGET_ENVIRONMENT, FLUTTER_FRAMEWORK,
                    ISIM_VERSION, layout, workspace_path)

def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

from macho import macho

def cpu_sample():
    v = list(map(int,pathlib.Path("/proc/stat").read_text().splitlines()[0].split()[1:]))
    return sum(v[:8]),v[3]+v[4]

def run_live(argv, log, max_seconds, progress):
    start = time.monotonic()
    next_heartbeat = start+10
    prev_cpu = cpu_sample()
    pos = 0
    timed_out = False
    with log.open("wb") as writer, log.open("rb") as reader:
        p = subprocess.Popen(argv, stdout=writer, stderr=subprocess.STDOUT, start_new_session=True)
        try:
            while p.poll() is None:
                # Prefix untrusted compiler diagnostics; they cannot become runner commands.
                for line in reader.read().decode("utf-8","replace").splitlines():
                    print("clang:",line,flush=True)
                now = time.monotonic()
                if now >= next_heartbeat:
                    total,idle = cpu_sample()
                    dt,di = total-prev_cpu[0],idle-prev_cpu[1]
                    print(f"[heartbeat] {progress}; elapsed={now-start:.0f}s cpu_busy={100*(dt-di)/max(1,dt):.1f}%",flush=True)
                    prev_cpu=(total,idle)
                    next_heartbeat=now+10
                if now-start >= max_seconds:
                    timed_out=True
                    os.killpg(p.pid,signal.SIGTERM)
                    try:
                        p.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(p.pid,signal.SIGKILL)
                    break
                time.sleep(0.25)
            rc = p.wait()
        finally:
            if p.poll() is None:
                os.killpg(p.pid,signal.SIGKILL)
                p.wait()
        for line in reader.read().decode("utf-8","replace").splitlines():
            print("clang:",line,flush=True)
    return rc, timed_out, round(time.monotonic()-start,3)

def nonempty_lines(name):
    return [x.strip() for x in os.environ.get(name,"").splitlines() if x.strip()]

base, platform_name, clang_sha = layout()
workspace = pathlib.Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
out = workspace_path(os.environ["CHECK_REPORT_DIR"], exist=False)
if out == workspace or out.exists():
    raise ValueError("Report directory must be a new workspace-relative directory")
out.mkdir(parents=True)
report_file = out / "report.json"
with pathlib.Path(os.environ["GITHUB_OUTPUT"]).open("a") as f:
    f.write("report="+str(report_file.relative_to(workspace))+"\n")
report = {"scope":"explicit compile-only native source subset", "target":TARGET, "target_platform":TARGET_PLATFORM, "deployment_target":DEPLOYMENT_TARGET, "target_architecture":TARGET_ARCH, "target_environment":TARGET_ENVIRONMENT, "minimum_os":MINIMUM_OS,
          "toolchain":json.loads((base/"verified.json").read_text()),
          "flutter_header_engine":ENGINE, "flutter_headers_kind":"pinned public source headers",
          "sources":[], "status":"failed"}
def save():
    report_file.write_text(json.dumps(report, indent=2)+"\n")
try:
    strict = os.environ.get("CHECK_STRICT_AVAILABILITY", "false")
    if strict not in ("true", "false"):
        raise ValueError("strict-availability must be true or false")
    report["strict_availability"] = strict == "true"
    if report["toolchain"]["target"] != TARGET:
        raise ValueError("Prepared target does not match deployment target")
    raw = nonempty_lines("CHECK_SOURCES")
    if not raw or len(raw)!=len(set(raw)):
        raise ValueError("Pass a non-empty list of distinct source paths")
    sources = [workspace_path(x, directory=False) for x in raw]
    include_dirs = [workspace_path(x,directory=True) for x in nonempty_lines("CHECK_INCLUDE_DIRS")]
    raw_maps = nonempty_lines("CHECK_MODULE_MAPS")
    module_maps = [workspace_path(x,directory=False) for x in raw_maps]
    if len(module_maps) != len(set(module_maps)) or any(p.suffix != ".modulemap" for p in module_maps):
        raise ValueError("module-maps must be distinct workspace-relative .modulemap files")
    report["explicit_module_maps"] = [{"path":x, "sha256":sha(p)} for x,p in zip(raw_maps,module_maps)]
    cxx_standard = os.environ.get("CHECK_CXX_STANDARD","17")
    if cxx_standard not in ("11","14","17","20","23"):
        raise ValueError("cxx-standard must be one of 11, 14, 17, 20, 23")
    report["cxx_standard"] = cxx_standard
    gn_raw = os.environ.get("CHECK_CXX_FLUTTER_GN_HEADERS", "")
    gn_headers = None
    if gn_raw:
        if TARGET != "arm64-apple-ios15.0":
            raise ValueError("Experimental exact Flutter GN C++ header profile is measured for ARM64 iPhoneOS 15.0 only")
        gn_headers = workspace_path(gn_raw,directory=True)
        manifest=json.loads((gn_headers/"manifest.json").read_text())
        expected_revs={"libcxx":"bd557f6f764d1e40b62528a13b124ce740624f8f","libcxxabi":"a4dda1589d37a7e4b4f7a81ebad01b1083f2e726"}
        if manifest["engine"] != ENGINE or manifest["source_revisions"] != expected_revs:
            raise ValueError("GN public header manifest source revision mismatch")
        config=gn_headers/"config/__config_site"
        data=config.read_bytes()
        blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if blob != "f5696925ff8a0b82b82b9ada99bf3c9009cef7bb" or sha(config)!=manifest["config_sha256"]:
            raise ValueError("Exact pinned public Flutter GN config mismatch")
        handler=gn_headers/"config/__assertion_handler"
        handler_data=handler.read_bytes()
        handler_blob=hashlib.sha1(b"blob "+str(len(handler_data)).encode()+b"\0"+handler_data).hexdigest()
        if handler_blob != "e76bd08b6ef8a399f0322e255ac9bf98fe16a134":
            raise ValueError("Exact pinned public Flutter GN assertion handler mismatch")
        if any(p.is_symlink() for p in gn_headers.rglob("*")):
            raise ValueError("Symlinks are not accepted in staged GN public header inputs")
        actual_files={str(p.relative_to(gn_headers)):sha(p) for p in gn_headers.rglob("*") if p.is_file() and p != gn_headers/"manifest.json"}
        if actual_files!=manifest["files"] or "libcxx/include/vector" not in actual_files or "libcxxabi/include/cxxabi.h" not in actual_files:
            raise ValueError("Staged GN public header file manifest mismatch")
        gn_compat=pathlib.Path(os.environ["ACTION_DIR"])/"compat/ios-gn-cxx-public"
        report["gn_cxx_public_declarations"]=[{"path":str(p.relative_to(gn_compat)),"sha256":sha(p)} for p in sorted(gn_compat.rglob('*.h'))]
        report["experimental_flutter_gn_cxx_headers"]={"path":gn_raw,"manifest_sha256":sha(gn_headers/"manifest.json"),"config_git_blob":blob,"assertion_handler_git_blob":handler_blob,"source_revisions":expected_revs,"abi_namespace":"__fl","vendor_libcxx_availability_annotations":False,"scope":"Flutter private ABI header compile-only, not Apple system libc++ compatibility"}
        print("Using exact public Flutter GN private __fl C++ header configuration; no Apple SDK or link/runtime proof.",flush=True)
    timeout = int(os.environ["CHECK_TIMEOUT"])
    if not 1<=timeout<=600:
        raise ValueError("timeout-seconds must be between 1 and 600")
    arc = os.environ["CHECK_ARC"]
    if arc not in ("true","false"):
        raise ValueError("arc must be true or false")
    override = os.environ.get("USER_FLUTTER_HEADERS","")
    flutter = workspace_path(override,directory=True) if override else base/"public-flutter-headers"/ENGINE
    if override:
        report["flutter_headers_kind"]="caller-supplied"
        report["flutter_header_engine"]=None
    profile = os.environ.get("CHECK_COMPATIBILITY_PROFILE","none")
    allowed_profiles=("none","macos-appkit") if IS_MACOS else ("none","flutter-umbrella")
    if profile not in allowed_profiles:
        raise ValueError(f"compatibility-profile for {TARGET_PLATFORM} must be one of {allowed_profiles}")
    report["compatibility_profile"] = profile
    adapter = None
    if profile != "none":
        adapter = pathlib.Path(os.environ["ACTION_DIR"])/"compat"/profile
        report["compatibility_declarations"] = [
            {"path":str(p.relative_to(adapter)), "sha256":sha(p)}
            for p in sorted(adapter.rglob("*.h"))
        ]
        shared = adapter.parent/"shared-public"
        if shared.is_dir():
            report["shared_public_declarations"] = [{"path":str(p.relative_to(shared)), "sha256":sha(p)} for p in sorted(shared.rglob("*.h"))]
        print("Using opt-in public compatibility declarations only (no SDK or runtime)", flush=True)
    sdk=base/f"isim-{ISIM_VERSION}-linux-x86_64"/"sdk"
    clang_dir=base/"clang/bin"
    langs={".c":"c",".cc":"c++",".cpp":"c++",".cxx":"c++",".m":"objective-c",".mm":"objective-c++"}
    for idx,(label,src) in enumerate(zip(raw,sources),1):
        record={"path":label,"source_sha256":sha(src),"status":"unsupported"}
        report["sources"].append(record)
        lang=langs.get(src.suffix.lower())
        if not lang:
            print(f"Unsupported source, not silently skipped: {label}",flush=True)
            continue
        is_cpp=lang in ("c++","objective-c++")
        is_objc=lang in ("objective-c","objective-c++")
        compiler=clang_dir/("clang++" if is_cpp else "clang")
        obj=out/f"{idx:03d}.o"
        log=out/f"{idx:03d}.log"
        argv=[str(compiler),"-target",TARGET,"-isysroot",str(sdk),
              "-F",str(sdk/"System/Library/Frameworks"), "-x",lang,
              "-std=c++"+cxx_standard if is_cpp else "-std=gnu17",
              "-Werror=return-type","-Werror=incompatible-pointer-types"]
        if strict == "true":
            argv += ["-Werror=unguarded-availability", "-Werror=unguarded-availability-new"]
        if is_cpp:
            # Never draw standard C++ headers from the Linux host. Supply valid
            # target headers via explicit include directories if the source needs them.
            argv += ["-nostdinc++"]
            if gn_headers:
                argv += ["-D_LIBCPP_DISABLE_AVAILABILITY=1","-fvisibility=hidden","-I",str(gn_headers/"config"),"-I",str(gn_headers/"libcxx/include"),"-I",str(gn_headers/"libcxxabi/include"),"-I",str(gn_compat)]
        else:
            argv += ["-Werror=implicit-function-declaration"]
        if is_objc:
            argv += ["-fblocks","-Werror=objc-method-access"]
            if module_maps:
                argv += ["-fmodules","-fno-implicit-module-maps", "-fmodules-cache-path="+str(out/"module-cache")]
                argv += ["-fmodule-map-file="+str(p) for p in module_maps]
            if arc=="true":
                argv+=["-fobjc-arc"]
        # Establish source platform branches before any plugin header is parsed.
        argv += ["-include","TargetConditionals.h"]
        argv += ["-I",str(flutter)]
        if adapter and is_objc:
            argv += ["-I",str(adapter)]
            prelude = adapter/"prelude.h"
            if prelude.is_file():
                argv += ["-include",str(prelude)]
        for d in include_dirs:
            argv+=["-I",str(d)]
        argv+=["-c",str(src),"-o",str(obj)]
        record.update(status="compile_error",log=log.name,compiler_argv=argv)
        progress=f"source {idx}/{len(raw)}; objects verified={sum(r['status']=='verified' for r in report['sources'])}"
        print(f"Compiling {label} [{progress}]",flush=True)
        rc,timed_out,elapsed=run_live(argv,log,timeout,progress)
        record.update(exit_code=rc,duration_seconds=elapsed)
        if timed_out:
            record["status"]="timeout"
        elif rc==0:
            try:
                record.update(macho=macho(obj),status="verified",object=obj.name)
                print(f"Verified {TARGET_ARCH.upper()} {PLATFORM_LABEL} Mach-O object: {label}",flush=True)
            except (ValueError,struct.error,OSError) as exc:
                record.update(status="invalid_object",error=str(exc))
        if record["status"]!="verified":
            obj.unlink(missing_ok=True)
        save()
    report["verified_count"]=sum(r["status"]=="verified" for r in report["sources"])
    report["requested_count"]=len(raw)
    if report["verified_count"]==len(raw):
        report["status"]="passed"
except Exception as exc:
    report["error"]=str(exc)
    print("Configuration/execution error:",exc,flush=True)
finally:
    save()
print(f"RESULT {report['status']}: {report.get('verified_count',0)}/{len(report['sources'])} verified selected native source objects (not a link or app build)",flush=True)
raise SystemExit(0 if report["status"]=="passed" else 1)
