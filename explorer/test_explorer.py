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


if __name__ == "__main__":
    main()
