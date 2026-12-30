"""Prepare exact public Flutter GN libc++ headers only, no SDK or runtime."""
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import tempfile

ENGINE = "95122026668d749d712dbdb069255e7385e5029f"
CONFIG_BLOB = "f5696925ff8a0b82b82b9ada99bf3c9009cef7bb"
CONFIG_PATH = "engine/src/flutter/build/secondary/flutter/third_party/libcxx/config/__config_site"
REVISIONS = {"libcxx":"bd557f6f764d1e40b62528a13b124ce740624f8f",
             "libcxxabi":"a4dda1589d37a7e4b4f7a81ebad01b1083f2e726"}

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True,timeout=240).strip()

root=pathlib.Path("gn-cxx-public").resolve()
assert not root.exists(),root
root.mkdir()
with tempfile.TemporaryDirectory(prefix="gn-cxx-public-") as temp:
    for name,rev in REVISIONS.items():
        checkout=pathlib.Path(temp)/name
        checkout.mkdir()
        git(checkout,"init","-q")
        url="https://llvm.googlesource.com/llvm-project/"+name
        git(checkout,"-c","protocol.version=2","fetch","--depth","1","--filter=blob:none",url,rev)
        git(checkout,"sparse-checkout","init","--cone")
        git(checkout,"sparse-checkout","set","include")
        git(checkout,"checkout","--detach","FETCH_HEAD")
        assert git(checkout,"rev-parse","HEAD")==rev
        records=git(checkout,"ls-tree","-r","HEAD","include").splitlines()
        assert records
        for line in records:
            meta,path=line.split("\t",1)
            mode,kind,blob=meta.split()
            assert mode in ("100644","100755") and kind=="blob",(name,line)
            orig=checkout/path
            assert orig.is_file() and not orig.is_symlink(),orig
            actual=git(checkout,"hash-object",path)
            assert actual==blob,(path,actual,blob)
            dest=root/name/path
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(orig,dest)
        license_file=checkout/"LICENSE.TXT"
        assert license_file.is_file() and not license_file.is_symlink(),license_file
        assert git(checkout,"hash-object","LICENSE.TXT")==git(checkout,"rev-parse","HEAD:LICENSE.TXT")
        shutil.copyfile(license_file,root/name/"LICENSE.TXT")
        print("Verified original public",name,rev,len(records),"include files, license retained",flush=True)
config=root/"config"/"__config_site"
config.parent.mkdir()
subprocess.run(["curl","--fail","--location","--show-error","--retry","2","--max-time","120","--output",str(config),
                "https://raw.githubusercontent.com/flutter/flutter/"+ENGINE+"/"+CONFIG_PATH],check=True,timeout=180)
data=config.read_bytes()
assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==CONFIG_BLOB
assert b"#define _LIBCPP_ABI_NAMESPACE __fl" in data
assert b"#define _LIBCPP_HAS_VENDOR_AVAILABILITY_ANNOTATIONS 0" in data
assert (root/"libcxx/include/vector").is_file() and (root/"libcxxabi/include/cxxabi.h").is_file()
manifest={"engine":ENGINE,"config_git_blob":CONFIG_BLOB,"config_sha256":digest(config),"source_revisions":REVISIONS,
          "public_gn_config":{"abi_namespace":"__fl","defines":["_LIBCPP_DISABLE_AVAILABILITY=1"],"cxx_flags":["-nostdinc++","-fvisibility=hidden"]},
          "origin":"Original public Flutter GN config and exact pinned upstream LLVM libcxx/libcxxabi include trees; no Apple SDK, no runtime object or library",
          "files":{str(p.relative_to(root)):digest(p) for p in sorted(root.rglob("*")) if p.is_file()}}
(root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
print("Verified config SHA256",manifest["config_sha256"],"files",len(manifest["files"]),flush=True)
