#!/usr/bin/env python3
"""Write Formula/pdfview.rb for a pdfview release.

    ./update.py            the latest release
    ./update.py 0.2.0      that one

The formula installs pdfview's own wheel and, for each dependency, the wheel that
the release's uv.lock names: the versions its tests ran with. Needs Python 3.11.
"""
import hashlib
import pathlib
import sys
import tomllib
import urllib.request

PYTHON = "3.15"              # a Homebrew python@ that uv.lock has wheels for
ARCH = "arm64"               # Homebrew has no prebuilt Python for Intel Macs: it would compile one first
REPO = "bstellato/pdfview"
FORMULA = pathlib.Path(__file__).parent / "Formula" / "pdfview.rb"


def get(url):
    with urllib.request.urlopen(url, timeout=60) as reply:
        return reply.read()


def wheel(package):
    """URL and checksum of the macOS wheel for this Python."""
    tag = "cp" + PYTHON.replace(".", "")
    found = [w for w in package["wheels"]
             if "-macosx_" in w["url"] and w["url"].endswith(f"_{ARCH}.whl")
             and (f"-{tag}-{tag}-" in w["url"] or "-py3-none-" in w["url"])]
    if len(found) != 1:
        sys.exit(f"{package['name']}: {len(found)} wheels for Python {PYTHON} on {ARCH}, expected one")
    return found[0]["url"], found[0]["hash"].removeprefix("sha256:")


def resource(package):
    url, sha256 = wheel(package)
    return f'''  resource "{package["name"]}" do
    url "{url}", using: :nounzip
    sha256 "{sha256}"
  end
'''


def formula(version):
    url = f"https://github.com/{REPO}/releases/download/v{version}/pdfview-{version}-py3-none-any.whl"
    lock, project = (tomllib.loads(get(f"https://raw.githubusercontent.com/{REPO}/v{version}/{name}").decode())
                     for name in ("uv.lock", "pyproject.toml"))
    packages = {p["name"]: p for p in lock["package"]}
    needs = sorted(d["name"] for d in packages["pdfview"]["dependencies"])
    for name in needs:
        if packages[name].get("dependencies"):
            sys.exit(f"{name} has dependencies of its own now: teach update.py about them")
    resources = "\n".join(resource(packages[name]) for name in needs)
    return f'''# Written by update.py: change it there.
class Pdfview < Formula
  include Language::Python::Virtualenv

  desc "PDF viewer for terminals that show kitty-graphics images"
  homepage "https://github.com/{REPO}"
  url "{url}", using: :nounzip
  sha256 "{hashlib.sha256(get(url)).hexdigest()}"
  license "{project["project"]["license"]}"

  depends_on arch: :{ARCH}
  depends_on :macos
  depends_on "python@{PYTHON}"

{resources}
  def install
    venv = virtualenv_create(libexec, "python{PYTHON}", system_site_packages: false)
    resources.each {{ |r| r.stage {{ venv.pip_install Pathname.pwd.glob("*.whl") }} }}
    venv.pip_install_and_link Pathname.pwd.glob("*.whl")
  end

  test do
    require "pty"
    assert_match version.to_s, shell_output("#{{bin}}/pdfview --version")
    # Open a PDF in a terminal and wait for the first page.
    PTY.spawn({{ "TERM" => "xterm-256color" }}, bin/"pdfview", test_fixtures("test.pdf")) do |screen, _keys, pid|
      frame = +""
      frame << screen.readpartial(4096) until frame.include?("\\e_Ga=T,f=100")
      Process.kill("TERM", pid)
    end
  end
end
'''


def latest():
    """The newest release, from where its web page redirects. The API limits anonymous requests per address,
    and CI machines share theirs."""
    with urllib.request.urlopen(f"https://github.com/{REPO}/releases/latest", timeout=60) as reply:
        _, found, version = reply.url.partition("/releases/tag/v")
    return version if found else sys.exit(f"no release found at {reply.url}")


def main():
    version = sys.argv[1] if len(sys.argv) > 1 else latest()
    FORMULA.write_text(formula(version))
    print(version)


if __name__ == "__main__":
    main()
