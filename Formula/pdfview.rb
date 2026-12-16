# Written by update.py: change it there.
class Pdfview < Formula
  include Language::Python::Virtualenv

  desc "PDF viewer for terminals that show kitty-graphics images"
  homepage "https://github.com/bstellato/pdfview"
  url "https://github.com/bstellato/pdfview/releases/download/v0.2.0/pdfview-0.2.0-py3-none-any.whl", using: :nounzip
  sha256 "2ca6b0ce448cfa190f79bccdd313cc0f5fd31218c026a25264860b72f98bd99b"
  license "AGPL-3.0-or-later"

  depends_on :macos
  depends_on "python@3.15"

  resource "pillow" do
    on_arm do
      url "https://files.pythonhosted.org/packages/72/f5/a6b0610f946e9b54ae888ba7ad29d6e2f8d9b11f69e212d70416b7186c09/pillow-13.0.0-cp315-cp315-macosx_11_0_arm64.whl", using: :nounzip
      sha256 "04a63720f79e22fd54d897c233a68314c50ca0603360f54ce2bd5db8f0f43782"
    end
    on_intel do
      url "https://files.pythonhosted.org/packages/ce/2b/00b5c3b401df538b5dbe311d3899730fae5ba1e21cb8b80a128887ac6747/pillow-13.0.0-cp315-cp315-macosx_10_15_x86_64.whl", using: :nounzip
      sha256 "20722cd5375533ad754053363a80b8fb30c79d37930a6f7228030e237ce3bd5d"
    end
  end

  resource "pypdfium2" do
    on_arm do
      url "https://files.pythonhosted.org/packages/e7/bb/bf88a781a53c905022b25b2d1fb742c908f86b8076403471f626cc41a508/pypdfium2-5.15.2-py3-none-macosx_13_0_arm64.whl", using: :nounzip
      sha256 "e71fe832e94421ac3c28d6a6ed4a9e61f22417089652d339f391c4ffc2a44c35"
    end
    on_intel do
      url "https://files.pythonhosted.org/packages/09/de/9e7eda3ee1c00228d72f7fc53a370d76eed51fe5fea25debc428ac684e35/pypdfium2-5.15.2-py3-none-macosx_13_0_x86_64.whl", using: :nounzip
      sha256 "7f296a298074d76fb7c3d1ecb80d7097a96778bf0ad9c5c48a0170e56e2c6821"
    end
  end

  def install
    venv = virtualenv_create(libexec, "python3.15", system_site_packages: false)
    resources.each { |r| r.stage { venv.pip_install Pathname.pwd.glob("*.whl") } }
    venv.pip_install_and_link Pathname.pwd.glob("*.whl")
  end

  test do
    require "pty"
    assert_match version.to_s, shell_output("#{bin}/pdfview --version")
    # Open a PDF in a terminal and wait for the first page.
    PTY.spawn({ "TERM" => "xterm-256color" }, bin/"pdfview", test_fixtures("test.pdf")) do |screen, _keys, pid|
      frame = +""
      frame << screen.readpartial(4096) until frame.include?("\e_Ga=T,f=100")
      Process.kill("TERM", pid)
    end
  end
end
