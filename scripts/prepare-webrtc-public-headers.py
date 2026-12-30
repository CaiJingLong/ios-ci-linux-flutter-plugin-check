"""Extract only exact public WebRTC SDK headers and upstream legal notices."""
import hashlib,json,pathlib,plistlib,stat,subprocess,zipfile

URL="https://github.com/webrtc-sdk/Specs/releases/download/150.7871.10/WebRTC.xcframework.zip"
SHA="932388d130d5ff97adcee4a03f217a66f5ed24826d498e41bf4f45875e3bd572"
REV="45da21b2e48019b9b7c4ef158e73aad7cfb7793e"
archive=pathlib.Path("webrtc-sdk.zip")
root=pathlib.Path("webrtc-public")
assert not root.exists() and not archive.exists()
subprocess.run(["curl","--fail","--location","--show-error","--retry","2","--max-time","240","--output",str(archive),URL],check=True,timeout=300)
assert hashlib.file_digest(archive.open("rb"),"sha256").hexdigest()==SHA
root.mkdir()
manifest={"release":"150.7871.10","source_revision":REV,"archive_sha256":SHA,"source":URL,"slices":{}}
with zipfile.ZipFile(archive) as z:
    infos=z.infolist()
    plist=[i for i in infos if pathlib.PurePosixPath(i.filename).name=="Info.plist" and i.filename.endswith(".xcframework/Info.plist")]
    assert len(plist)==1,[i.filename for i in plist]
    prefix=plist[0].filename.removesuffix("Info.plist")
    metadata=plistlib.loads(z.read(plist[0]))
    for platform in ("ios","macos"):
        selected=[s for s in metadata["AvailableLibraries"] if s["SupportedPlatform"]==platform and not s.get("SupportedPlatformVariant") and "arm64" in s["SupportedArchitectures"]]
        assert len(selected)==1,selected
        s=selected[0]
        base=prefix+s["LibraryIdentifier"]+"/"+s["LibraryPath"]+"/"
        umbrellas=[i for i in infos if i.filename.startswith(base) and i.filename.endswith("/Headers/WebRTC.h") and not stat.S_ISLNK(i.external_attr>>16)]
        assert len(umbrellas)==1,[i.filename for i in umbrellas]
        headers=umbrellas[0].filename.removesuffix("WebRTC.h")
        count=0
        for i in infos:
            if i.is_dir() or not i.filename.startswith(headers):
                continue
            rel=pathlib.PurePosixPath(i.filename[len(headers):])
            assert not rel.is_absolute() and ".." not in rel.parts
            assert not stat.S_ISLNK(i.external_attr>>16),i.filename
            assert rel.suffix in (".h",".hpp",".inc",".modulemap"),i.filename
            dest=root/platform/"WebRTC"/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(z.read(i)); count+=1
        manifest["slices"][platform]={"identifier":s["LibraryIdentifier"],"supported_architectures":s["SupportedArchitectures"],"header_count":count}
        print("Verified actual WebRTC SDK",platform,s["LibraryIdentifier"],count,"public headers")
for name,blob in {"LICENSE":"4c41b7b251e2f7606c70fad48eb92c8a2bc8e357","PATENTS":"190607ac2619bcb28f5c3af61a2fda3953364f7c","AUTHORS":"e9f6f9b90cd4ecb805a1b8cf31ea73c49bbb4456"}.items():
    path=root/name
    subprocess.run(["curl","--fail","--location","--show-error","--max-time","60","--output",str(path),"https://raw.githubusercontent.com/livekit/libwebrtc/"+REV+"/"+name],check=True,timeout=90)
    data=path.read_bytes()
    assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==blob,name
manifest["files"]={str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(root.rglob("*")) if p.is_file()}
(root/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
archive.unlink()
print("Published only actual WebRTC SDK headers, public notices and manifest; no third-party binary or Apple SDK",flush=True)
