from io import StringIO
from unittest import TestCase, main

from build import LABELS, totals
from main import health, labels


class ValidationTests(TestCase):
    def test_export(self):
        status = health()
        self.assertFalse(status["inference"])
        self.assertEqual(status["labels"], len(LABELS))
        all_labels = labels("", "name")
        self.assertEqual([r["label"] for r in all_labels["labels"]], sorted(LABELS))
        self.assertEqual(sum(r["quantity"] for r in all_labels["labels"]), status["total"])
        for row in all_labels["labels"]:
            filtered = labels(row["label"], "size")
            self.assertEqual(filtered, {"total": status["total"], "labels": [row]})
        self.assertFalse(labels("unknown", "size")["labels"])

    def test_invalid_metadata(self):
        for line in ("x,1,0,0,1", "x,0,0,0,0", "x,1,0", "x,1,0,0,2"):
            with self.assertRaisesRegex(ValueError, "Invalid label encoding"):
                totals(StringIO("filename," + ",".join(LABELS) + "\n" + line))

    def test_low_support(self):
        with self.assertRaisesRegex(ValueError, "Insufficient aggregate support"):
            totals(StringIO("filename," + ",".join(LABELS) + "\nx,1,0,0,0"))



    def test_invalid_source_preserves_export(self):
        import build
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import patch

        header = "filename," + ",".join(LABELS)
        private = "anonymous-record"
        valid = private + ",1,0,0,0"
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "explorer"
            root.mkdir()
            src = root.parent / "dataset/valid/_classes.csv"
            src.parent.mkdir(parents=True)
            output = root / "labels.sqlite"
            output.write_bytes(b"last good release")
            with patch.object(build, "ROOT", root):
                for data, line in [(header+"\n"+valid+"\n"+valid,3), (header+"\n,1,0,0,0",2),
                                   (header.replace("Glioma",""),1), (header.replace("Glioma,Meningioma","Meningioma,Glioma"),1)]:
                    src.write_text(data)
                    with self.assertRaisesRegex(ValueError, f"line {line}") as error:
                        build.build()
                    self.assertNotIn(private, str(error.exception))
                    self.assertEqual(output.read_bytes(), b"last good release")

    def test_http(self):
        import main as service
        from fastapi.testclient import TestClient
        from unittest.mock import patch
        with TestClient(service.app) as client:
            rows = client.get("/api/labels").json()
            self.assertEqual(sum(item["quantity"] for item in rows["labels"]), 502)
            self.assertEqual(client.get("/api/labels?label=none").json(), {"total":502, "labels":[]})
            self.assertEqual(client.get("/api/labels?order=invalid").status_code, 422)
            with patch.object(service,"DATABASE","file:missing.sqlite?mode=ro"):
                self.assertEqual(client.get("/api/labels").status_code, 503)


if __name__ == "__main__":
    main()
