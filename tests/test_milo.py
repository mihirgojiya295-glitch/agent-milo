import os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from milo import Milo
from milo.lang import detect
from milo.media import create_image, create_video
from milo.tools import calculator, file_read

class TestMilo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.milo = Milo(memory_path=os.path.join(self.tmp.name, "mem.json"),
                         out_dir=self.tmp.name, file_root=self.tmp.name)
    def tearDown(self): self.tmp.cleanup()

    def test_calculator(self):
        self.assertEqual(calculator("12 * (3 + 4)"), "12 * (3 + 4) = 84")
        with self.assertRaises(Exception): calculator("__import__('os')")
    def test_kb_answer_with_source(self):
        r = self.milo.chat("What is overfitting in machine learning?")
        self.assertIn("kb_search", r["tools_used"]); self.assertTrue(r["sources"])
    def test_abstains_unknown(self):
        r = self.milo.chat("What is the capital of the planet Zorblax in 3025?")
        self.assertEqual(r["tools_used"], ["fallback"])
    def test_code_write_and_run(self):
        r = self.milo.chat("write python code for fibonacci")
        self.assertIn("def fibonacci", r["answer"])
    def test_code_explain(self):
        r = self.milo.chat("explain this code:\n```python\ndef add(a, b):\n    return a + b\n```")
        self.assertIn("add(a, b)", r["answer"])
    def test_memory(self):
        self.milo.chat("My name is Mihir")
        self.assertIn("Mihir", self.milo.chat("What is my name?")["answer"])
    def test_multistep(self):
        r = self.milo.chat("calculate 6*7 and then write code for factorial")
        self.assertEqual(r["tools_used"], ["calculator", "code_write"])
        self.assertIn("42", r["answer"])
    def test_file_read_sandbox(self):
        with open(os.path.join(self.tmp.name, "note.txt"), "w") as f: f.write("hello milo")
        self.assertEqual(file_read("note.txt", root=self.tmp.name), "hello milo")
        with self.assertRaises(ValueError): file_read("../secret.txt", root=self.tmp.name)
    def test_image_placeholder(self):
        r = create_image("a robot in space", self.tmp.name)
        self.assertTrue(r["placeholder"]); self.assertTrue(os.path.getsize(r["path"]) > 1000)
        with open(r["path"], "rb") as f: self.assertEqual(f.read(8), b"\x89PNG\r\n\x1a\n")
    def test_video_placeholder(self):
        r = create_video("a robot dancing", self.tmp.name)
        self.assertTrue(r["placeholder"])
        with open(r["path"], "rb") as f: self.assertEqual(f.read(6), b"GIF89a")
    def test_media_via_chat(self):
        r = self.milo.chat("make an image of a sunset over Jamnagar")
        self.assertIn("image_create", r["tools_used"])
    def test_language_detection(self):
        self.assertEqual(detect("machine learning kya hai bhai batao")["code"], "hinglish")
        self.assertEqual(detect("मशीन लर्निंग क्या है")["code"], "hi")
        self.assertEqual(detect("મશીન લર્નિંગ શું છે")["code"], "gu")
        self.assertEqual(detect("kem cho bhai, mane code banavo")["code"], "gu-roman")
        self.assertEqual(detect("What is machine learning?")["code"], "en")
        self.assertEqual(detect("こんにちは世界")["code"], "ja")
    def test_hinglish_reply_and_kb(self):
        r = self.milo.chat("bhai machine learning kya hai samjhao")
        self.assertEqual(r["language"]["code"], "hinglish")
        self.assertIn("kb_search", r["tools_used"])
    def test_gujarati_greeting_reply(self):
        r = self.milo.chat("kem cho")
        self.assertIn("Kem cho", r["answer"])

if __name__ == "__main__":
    unittest.main()
