"""Run the synthetic tests in temporary copies. This never opens your reading copy."""
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import demo
from release_prep.checks import Stop
from release_prep.archives import pack, unpack


class Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.anchors, self.links, self.articles = [], [], 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in {"script", "iframe", "base", "img", "object", "embed", "form", "link"}:
            raise ValueError("Unexpected active or external content")
        if any(k.startswith("on") or k == "src" for k in a):
            raise ValueError("Unexpected active attribute")
        if tag == "article":
            self.articles += 1
        if "id" in a:
            self.anchors.append(a["id"])
        if "href" in a:
            self.links.append(a["href"])


class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix="rpt-")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.base = Path(cls.temp.name)
        demo.copy_code(cls.base)
        cls.logs, cls.note, cls.counts, cls.words = demo.replay(cls.base)
        cls.good = demo.products(cls.logs,cls.note,cls.counts)

    def reject(self, values, reason):
        with self.assertRaises(Stop) as ex:
            demo.verify(values, self.good, self.words)
        self.assertEqual(ex.exception.reasons, (reason,))

    def changed_site(self, page, comment=b""):
        blob = pack("dist", {"index.html":page}, comment)
        return {**self.good, "package/site.zip":blob,
                "package/site.zip.sha256":demo.sidecar("site.zip",blob)}

    def test_site_navigation(self):
        page = self.good["index.html"]
        self.assertEqual(unpack(self.good["package/site.zip"], "dist")[0], {"index.html":page})
        reader = Reader()
        reader.feed(page.decode())
        reader.close()
        self.assertEqual(reader.articles,10)
        self.assertEqual(len(reader.anchors),len(set(reader.anchors)))
        self.assertTrue({"#conjecture","#withdrawal","#example","#estimate","#scope"} <= set(reader.links))
        self.assertTrue(all(link.startswith("#") and link[1:] in reader.anchors for link in reader.links))

    def test_pristine(self):
        demo.verify(self.good,self.good,self.words)
        self.assertEqual(self.counts["checked_lines"],32)
        self.assertEqual(self.counts["pending"],0)
        self.assertEqual(self.counts["rejected"],0)

    def test_rehashed_marker(self):
        demo.expect_rejection(self.good,self.words)

    def test_encoded_marker(self):
        encoded = "".join("%%%02x"%x for x in self.words[3].encode()).encode()
        self.reject(self.changed_site(self.good["index.html"]+encoded),"RESIDUAL")

    def test_changed_math(self):
        html = self.good["index.html"]
        self.assertIn(b"e^{-t}",html)
        self.reject(self.changed_site(html.replace(b"e^{-t}", b"e^{+t}")),"CONTENT_CHANGED")

    def test_false_scope(self):
        self.reject({**self.good,"package/SCOPE.md":b"Parent adopted both results."},"CONTENT_CHANGED")

    def test_comment(self):
        self.reject(self.changed_site(self.good["index.html"],b"extra"),"COMMENT")

    def test_changed_sidecar(self):
        self.reject({**self.good,"package/logs.zip.sha256":b"unexpected"},"CHECKSUM")

    def test_extra_member(self):
        self.reject({**self.good,"unlisted":b"extra"},"MEMBER_SET")

    def test_loose_copy(self):
        self.reject({**self.good,"index.html":b"other"},"CONTENT_CHANGED")

    def test_repeat_and_invalid_input(self):
        d = self.base/"reading"
        d.mkdir()
        old = demo.OUTPUT
        self.addCleanup(setattr,demo,"OUTPUT",old)
        demo.OUTPUT = d
        with self.assertRaises(Stop) as ex:
            demo.execute(False)
        self.assertEqual(ex.exception.reasons,("OUTPUT_EXISTS",))
        self.assertFalse(list(d.iterdir()))
        result = subprocess.run([sys.executable,"-I","-B",str(ROOT/"demo.py"),"--input","example"],
                                stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
        self.assertEqual(result.returncode,2)

    def test_wrong_archive(self):
        bad = self.base/"wrong.zip"
        bad.write_bytes(demo.FIXTURE.read_bytes()+b"tail")
        with self.assertRaises(Stop):
            demo.unpack(bad)

    def test_check_without_copy(self):
        import io
        from contextlib import redirect_stdout
        missing = self.base/"missing-reading"
        old = demo.OUTPUT
        self.addCleanup(setattr,demo,"OUTPUT",old)
        demo.OUTPUT = missing
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = demo.main(["check"])
        self.assertEqual(code,1)
        self.assertTrue(buf.getvalue().startswith("NO_COPY | "))

    def test_reader_layout_details(self):
        html = self.good["index.html"].decode("utf-8")
        self.assertIn("section:target{",html)
        self.assertIn('<section id="scope"><h2>What does the record establish?</h2>',html)
        self.assertIn(".numbered{",html)
        self.assertEqual(html.count('<pre class="record numbered">'),32)
        self.assertIn('<pre class="record numbered"> 1  {',html)
        self.assertIn('<pre class="record numbered">13  {',html)


def run():
    for suite,prefix,count in (("check_workshop","run",49),("check_workshop_review","probe",19)):
        with tempfile.TemporaryDirectory(prefix="rpt-") as folder:
            base = Path(folder)
            demo.copy_code(base)
            result = subprocess.run([sys.executable,"-I","-B","-O",str(base/"src"/"tests"/(suite+".py")),
                                     str(demo.FIXTURE),prefix],cwd=base,capture_output=True,
                                    stdin=subprocess.DEVNULL,timeout=300)
            if result.returncode or result.stderr or sum(
                    line.startswith(b"PASS ") for line in result.stdout.splitlines()) != count:
                print(suite+" failed. Its output follows.")
                print((result.stdout+result.stderr).decode("ascii","backslashreplace"), flush=True)
                return 1
            print(f"{suite}: {count}/{count} passed", flush=True)
    tests = unittest.defaultTestLoader.loadTestsFromTestCase(DemoTests)
    return 0 if unittest.TextTestRunner(verbosity=2).run(tests).wasSuccessful() else 1


if __name__=="__main__":
    sys.exit(run())
