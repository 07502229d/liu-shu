#!/usr/bin/env python3
"""Build the three 六叔 Android APKs (WebView wrapper around each static app)
with aapt2/javac/d8 directly — no Gradle. Keystore lives outside the repo."""
import os, subprocess, sys, zipfile, shutil
from PIL import Image, ImageDraw, ImageFont

HOME = os.path.expanduser("~")
JAVA = f"{HOME}/workspace/tools/jdk-17/bin"
SDK = f"{HOME}/workspace/tools/android-sdk"
BT = f"{SDK}/build-tools/34.0.0"
JAR = f"{SDK}/platforms/android-34/android.jar"
ROOT = f"{HOME}/workspace/liu-shu-web"
KEYS = f"{HOME}/workspace/liu-shu-keys"
SERIF = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"

VERSION_CODE = 5
VERSION_NAME = "1.4"

APPS = [
    ("math",   "hk.liushu.math",   "六叔（數學模型版）", f"{ROOT}/site/app/liu-shu/index.html",  "#0b3d2e"),
    ("xuanxue","hk.liushu.xuanxue","六叔（玄學版）",     f"{ROOT}/site/app/xuanxue/index.html",  "#0d2c52"),
    ("astro",  "hk.liushu.astro",  "六叔（星相版）",     f"{ROOT}/site/app/astro/index.html",    "#2b1650"),
]

ENV = dict(os.environ)
ENV["PATH"] = f"{HOME}/workspace/tools/jdk-17/bin:" + ENV.get("PATH", "")
ENV["JAVA_HOME"] = f"{HOME}/workspace/tools/jdk-17"

def run(cmd, **kw):
    kw.setdefault("env", ENV)
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        print("FAILED:", " ".join(cmd)); print(r.stdout[-1500:]); print(r.stderr[-1500:]); sys.exit(1)
    return r

def make_icons(color, outdir):
    dens = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
    for d, size in dens.items():
        md = os.path.join(outdir, f"mipmap-{d}")
        os.makedirs(md, exist_ok=True)
        img = Image.new("RGB", (size, size), color)
        dr = ImageDraw.Draw(img)
        dr.rounded_rectangle([size*0.05, size*0.05, size*0.95, size*0.95], radius=size*0.14, outline="#c9a227", width=max(2, size//32))
        f = ImageFont.truetype(SERIF, int(size*0.5))
        dr.text((size/2, size/2), "六叔", font=f, fill="#e8cf7a", anchor="mm")
        img.save(os.path.join(md, "ic_launcher.png"))

def main():
    os.makedirs(KEYS, exist_ok=True)
    ks = os.path.join(KEYS, "liushu-release.keystore")
    pwfile = os.path.join(KEYS, "keystore-password.txt")
    if not os.path.exists(ks):
        pw = subprocess.run(["openssl", "rand", "-base64", "24"], capture_output=True, text=True).stdout.strip()
        open(pwfile, "w").write(pw + "\n")
        os.chmod(pwfile, 0o600)
        run([f"{JAVA}/keytool", "-genkeypair", "-keystore", ks, "-alias", "liushu",
             "-keyalg", "RSA", "-keysize", "2048", "-validity", "10000",
             "-storepass", pw, "-keypass", pw, "-dname", "CN=Liu Shu, O=Liu Shu, C=HK"])
        print("keystore created")
    pw = open(pwfile).read().strip()

    dist = os.path.join(ROOT, "dist"); os.makedirs(dist, exist_ok=True)
    only = sys.argv[1:]
    apps = [a for a in APPS if not only or a[0] in only]
    for key, pkg, label, html, color in apps:
        work = os.path.join(ROOT, "android", "build", key)
        shutil.rmtree(work, ignore_errors=True)
        os.makedirs(os.path.join(work, "assets")); os.makedirs(os.path.join(work, "res"))
        os.makedirs(os.path.join(work, "src")); os.makedirs(os.path.join(work, "classes")); os.makedirs(os.path.join(work, "dex"))
        shutil.copy(html, os.path.join(work, "assets", "index.html"))
        manifest = open(os.path.join(ROOT, "android", "AndroidManifest.xml"), encoding="utf-8").read()
        manifest = manifest.replace("__PACKAGE__", pkg).replace("__LABEL__", label).replace("__VCODE__", str(VERSION_CODE)).replace("__VNAME__", VERSION_NAME)
        mpath = os.path.join(work, "AndroidManifest.xml"); open(mpath, "w", encoding="utf-8").write(manifest)
        jsrc = open(os.path.join(ROOT, "android", "src", "MainActivity.java"), encoding="utf-8").read().replace("__PACKAGE__", pkg)
        jpath = os.path.join(work, "src", "MainActivity.java"); open(jpath, "w", encoding="utf-8").write(jsrc)
        make_icons(color, os.path.join(work, "res"))
        run([f"{BT}/aapt2", "compile", "--dir", os.path.join(work, "res"), "-o", os.path.join(work, "res.zip")])
        unsigned = os.path.join(work, "unsigned.apk")
        run([f"{BT}/aapt2", "link", "-o", unsigned, "-I", JAR, "--manifest", mpath,
             "-A", os.path.join(work, "assets"), os.path.join(work, "res.zip")])
        run([f"{JAVA}/javac", "-cp", JAR, "-d", os.path.join(work, "classes"), jpath])
        run([f"{BT}/d8", "--output", os.path.join(work, "dex"),
             *[os.path.join(dp, f) for dp, _, fs in os.walk(os.path.join(work, "classes")) for f in fs if f.endswith(".class")]])
        withzip = os.path.join(work, "withdex.apk")
        with zipfile.ZipFile(unsigned, "a", zipfile.ZIP_DEFLATED) as z:
            z.write(os.path.join(work, "dex", "classes.dex"), "classes.dex")
        aligned = os.path.join(work, "aligned.apk")
        run([f"{BT}/zipalign", "-f", "4", unsigned, aligned])
        out = os.path.join(dist, f"liushu-{key}-v{VERSION_NAME}.apk")
        run([f"{BT}/apksigner", "sign", "--ks", ks, "--ks-pass", f"pass:{pw}", "--key-pass", f"pass:{pw}",
             "--out", out, aligned])
        v = run([f"{BT}/apksigner", "verify", "--print-certs", out])
        b = run([f"{BT}/aapt2", "dump", "badging", out])
        first = [l for l in b.stdout.splitlines() if l.startswith("package:")][0]
        print(f"OK {out} ({os.path.getsize(out):,} bytes) {first}")
    print("ALL APKS BUILT")

if __name__ == "__main__":
    main()
