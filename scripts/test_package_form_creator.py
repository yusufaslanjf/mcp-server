"""Exercise the standalone OpenAI build using only its own source files."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = Path("integrations/chatgpt/form-creator")
BUILDER = Path("scripts/package_form_creator.py")
AUTH = Path("submission/form-creator-oauth.json")


class FormCreatorBuild(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / PACKAGE
        self.output = self.root / "upload.zip"
        shutil.copytree(ROOT / PACKAGE, self.source)
        for path in (BUILDER, AUTH):
            (self.root / path.parent).mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / path, self.root / path)

    def build(self, *, check=True):
        return subprocess.run(
            [sys.executable, str(BUILDER), "--output", str(self.output)],
            cwd=self.root, capture_output=True, text=True, check=check,
        )

    def test_portal_only_auth_and_reproducible_build(self):
        original = {p.relative_to(self.source).as_posix(): p.read_bytes()
                    for p in self.source.rglob("*") if p.is_file()}
        local = json.loads(original["mcp.json"])["mcpServers"]["jotform"]
        self.assertEqual(set(local), {"url", "type"})
        self.build()
        first = self.output.read_bytes()
        with ZipFile(self.output) as bundle:
            self.assertEqual(sorted(original), bundle.namelist())
            for name, contents in original.items():
                self.assertEqual(contents, (self.source / name).read_bytes())
                if name != "mcp.json":
                    self.assertEqual(bundle.read(name), contents)
            server = json.loads(bundle.read("mcp.json"))["mcpServers"]["jotform"]
            auth = server.pop("extensions")["com.openai"]["auth"]
            self.assertEqual(server, local)
            self.assertEqual(auth, json.loads((self.root / AUTH).read_bytes()))
            self.assertEqual(auth["client"], {"mode": "dcr"})
            for field in ("authorizationUrl", "tokenUrl", "registrationUrl"):
                self.assertTrue(auth[field].startswith("https://oauth2.jotform.com/"))
        self.build()
        self.assertEqual(first, self.output.read_bytes())

    def test_jotform_tool_access(self):
        self.build()
        with ZipFile(self.output) as bundle:
            mcp = json.loads(bundle.read("mcp.json"))
            self.assertEqual(set(mcp["mcpServers"]), {"jotform"})
            server = mcp["mcpServers"]["jotform"]
            self.assertEqual(server["url"], "https://mcp.jotform.com/chatgpt-v6-app")
            self.assertEqual(server["type"], "streamable-http")
            options = server["extensions"]["com.openai"]
            self.assertEqual(set(options), {"auth"})
            self.assertEqual(options["auth"]["baseScopes"], ["full"])

    def test_unexpected_files_block_export(self):
        (self.source / ".app.json").write_text("{}")
        result = self.build(check=False)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Unexpected file", result.stderr)
        self.assertFalse(self.output.exists())

    def test_incomplete_oauth_blocks_export(self):
        path = self.root / AUTH
        auth = json.loads(path.read_bytes())
        del auth["registrationUrl"]
        path.write_text(json.dumps(auth))
        self.assertNotEqual(self.build(check=False).returncode, 0)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
