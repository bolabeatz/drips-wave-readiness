import json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

class TestAuditCLI(unittest.TestCase):
    def test_fix_creates_files(self):
        with tempfile.TemporaryDirectory() as d:
            subprocess.run([sys.executable, "-m", "project_prep.cli", d, "--fix", "--fail-under", "0"], cwd=ROOT, check=True)
            for name in (".gitignore", "CODE_OF_CONDUCT.md", "CONTRIBUTING.md", "CHANGELOG.md", "SECURITY.md"):
                self.assertTrue((Path(d)/name).exists(), name)

    def test_json_output(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"README.md").write_text("# Test\n" + ("line\n"*25))
            (Path(d)/"LICENSE").write_text("MIT License")
            proc = subprocess.run([sys.executable, "-m", "project_prep.cli", d, "--format", "json"], cwd=ROOT, capture_output=True, text=True)
            data = json.loads(proc.stdout)
            self.assertIn("findings", data)
            self.assertIn("score", data)
            self.assertGreater(len(data["findings"]), 0)

    def test_packet(self):
        with tempfile.TemporaryDirectory() as d:
            (Path(d)/"README.md").write_text("# Test\n" + ("line\n"*25))
            (Path(d)/"LICENSE").write_text("MIT License")
            proc = subprocess.run([sys.executable, "-m", "project_prep.cli", d, "--packet"], cwd=ROOT, capture_output=True, text=True)
            self.assertIn("Submission Packet", proc.stdout)

    def test_ignore_controls(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root/"README.md").write_text("# Test\n" + ("line\n"*25))
            (root/"LICENSE").write_text("MIT License")
            (root/".project-prep.json").write_text(json.dumps({"ignore": ["DOC-004"]}))
            proc = subprocess.run([sys.executable, "-m", "project_prep", d, "--format", "json"], cwd=ROOT, capture_output=True, text=True)
            data = json.loads(proc.stdout)
            ignored = [f for f in data["findings"] if f["id"] == "DOC-004"][0]
            self.assertEqual(ignored["status"], "skip")

    def test_non_git_scans_all_files(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            secret_dir = root / "node_modules" / "pkg"
            secret_dir.mkdir(parents=True)
            token = "ghp_" + ("a" * 36)
            (secret_dir / "secret.txt").write_text(f'TOKEN = "{token}"\n')
            proc = subprocess.run([sys.executable, "-m", "project_prep", d, "--format", "json"], cwd=ROOT, capture_output=True, text=True)
            data = json.loads(proc.stdout)
            sec = [f for f in data["findings"] if f["id"] == "SEC-001"][0]
            self.assertEqual(sec["status"], "fail")
            self.assertIn("node_modules/pkg/secret.txt", sec.get("paths", []))

if __name__ == "__main__":
    unittest.main()
