import unittest

from analyzer import AnnotationDataError, analyze_rows


def rows(pairs):
    output = []
    for item_id, first, second in pairs:
        output.extend([
            {"item_id": item_id, "annotator": "reviewer_a", "label": first},
            {"item_id": item_id, "annotator": "reviewer_b", "label": second},
        ])
    return output


class AgreementTests(unittest.TestCase):
    def test_perfect_agreement_returns_kappa_one(self):
        report = analyze_rows(rows([
            ("1", "yes", "yes"), ("2", "no", "no"), ("3", "yes", "yes")
        ]))
        self.assertEqual(report["percent_agreement"], 100.0)
        self.assertEqual(report["cohens_kappa"], 1.0)
        self.assertEqual(report["disagreement_count"], 0)

    def test_disagreement_and_confusion_matrix_are_reported(self):
        report = analyze_rows(rows([
            ("1", "yes", "yes"), ("2", "yes", "no"),
            ("3", "no", "no"), ("4", "no", "yes"),
        ]))
        self.assertEqual(report["percent_agreement"], 50.0)
        self.assertEqual(report["disagreement_count"], 2)
        self.assertEqual(report["confusion_matrix"]["yes"]["no"], 1)
        self.assertEqual(len(report["disagreements"]), 2)

    def test_requires_exactly_two_annotators(self):
        with self.assertRaisesRegex(AnnotationDataError, "Exactly two"):
            analyze_rows([
                {"item_id": "1", "annotator": "only_one", "label": "yes"}
            ])

    def test_incomplete_pairs_are_rejected(self):
        with self.assertRaisesRegex(AnnotationDataError, "missing an annotation"):
            analyze_rows([
                {"item_id": "1", "annotator": "a", "label": "yes"},
                {"item_id": "2", "annotator": "a", "label": "no"},
                {"item_id": "2", "annotator": "b", "label": "no"},
            ])

    def test_duplicate_item_annotator_is_rejected(self):
        with self.assertRaisesRegex(AnnotationDataError, "duplicate annotation"):
            analyze_rows([
                {"item_id": "1", "annotator": "a", "label": "yes"},
                {"item_id": "1", "annotator": "a", "label": "no"},
                {"item_id": "1", "annotator": "b", "label": "yes"},
            ])

    def test_empty_values_are_rejected(self):
        with self.assertRaisesRegex(AnnotationDataError, "'label' is empty"):
            analyze_rows([
                {"item_id": "1", "annotator": "a", "label": ""},
                {"item_id": "1", "annotator": "b", "label": "yes"},
            ])

    def test_empty_input_is_rejected(self):
        with self.assertRaisesRegex(AnnotationDataError, "no records"):
            analyze_rows([])

    def test_input_rows_are_not_modified(self):
        source = rows([("1", "yes", "yes"), ("2", "no", "no")])
        original = [row.copy() for row in source]
        analyze_rows(source)
        self.assertEqual(source, original)

    def test_degenerate_distribution_reports_undefined_kappa(self):
        report = analyze_rows(rows([
            ("1", "yes", "yes"), ("2", "yes", "yes")
        ]))
        self.assertEqual(report["cohens_kappa"], 1.0)


if __name__ == "__main__":
    unittest.main()
