import csv
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


EVAL = Path(__file__).resolve().parents[1]
ROOT = EVAL.parents[3]


def write_csv(path, fields, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream))


def run(script, *args, expect=0):
    result = subprocess.run(
        [sys.executable, str(EVAL / script), *map(str, args)],
        text=True, capture_output=True, check=False,
    )
    if result.returncode != expect:
        raise AssertionError(
            f"{script} returned {result.returncode}, expected {expect}\n"
            f"stdout: {result.stdout}\nstderr: {result.stderr}"
        )
    return result


class EvaluationToolsTest(unittest.TestCase):
    def test_synthetic_packet_lock_agreement_and_analysis(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            answers = base / "answers.csv"
            write_csv(answers, ["query_id", "condition", "answer_text"], [
                {"query_id": "Q01", "condition": "A", "answer_text": "Synthetic answer A."},
                {"query_id": "Q01", "condition": "C", "answer_text": "Synthetic answer C."},
            ])
            packets, private = base / "packets", base / "private"
            key = private / "key.csv"
            run("prepare_rating_packets.py", "--pass", "correctness",
                "--answers", answers, "--rater-code", "R1", "--output-dir", packets,
                "--private-key", key, "--seed", "55", "--order-seed", "101")
            answer_sheet = packets / "R1" / "correctness" / "answer_ratings.csv"
            fact_sheet = packets / "R1" / "correctness" / "fact_ratings.csv"
            self.assertNotIn("evidence_passages", read_csv(answer_sheet)[0])
            self.assertNotIn("condition", read_csv(answer_sheet)[0])
            self.assertNotIn("evidence_passages", read_csv(fact_sheet)[0])
            self.assertFalse((packets / "R1" / "correctness" / "packet_audit.json").exists())
            self.assertTrue((private / "key_correctness_packet_audit.json").is_file())

            for path, score in [(answer_sheet, "4"), (fact_sheet, "2")]:
                rows = read_csv(path)
                for row in rows:
                    if "correctness_1_to_5" in row:
                        row["correctness_1_to_5"] = score
                    if "score_0_to_2" in row:
                        row["score_0_to_2"] = score
                        if row.get("q05_d1_speed_form_only_score_0_to_2") is not None:
                            row["q05_d1_speed_form_only_score_0_to_2"] = ""
                write_csv(path, list(rows[0]), rows)
            # Rater 2 has the same IDs/items but independently saved sheets.
            r2_answer, r2_fact = base / "r2_answer.csv", base / "r2_fact.csv"
            write_csv(r2_answer, list(read_csv(answer_sheet)[0]), read_csv(answer_sheet))
            write_csv(r2_fact, list(read_csv(fact_sheet)[0]), read_csv(fact_sheet))
            lock = private / "first_pass_lock.json"
            run("lock_first_pass.py", "--r1-answer", answer_sheet, "--r1-fact", fact_sheet,
                "--r2-answer", r2_answer, "--r2-fact", r2_fact, "--output", lock)
            self.assertTrue(json.loads(lock.read_text())["locked"])
            changed_answers = base / "changed_answers.csv"
            write_csv(changed_answers, ["query_id", "condition", "answer_text"], [
                {"query_id": "Q01", "condition": "A", "answer_text": "Changed answer A."},
                {"query_id": "Q01", "condition": "C", "answer_text": "Synthetic answer C."},
            ])
            answer_hash_rejected = run(
                "prepare_rating_packets.py", "--pass", "groundedness",
                "--answers", changed_answers, "--rater-code", "R1",
                "--output-dir", base / "answer_hash_packets",
                "--private-key", key, "--first-pass-lock", lock,
                "--corpus", base / "wrong_corpus.json", expect=2,
            )
            self.assertIn("answers_input_sha256", answer_hash_rejected.stderr)
            wrong_corpus = base / "wrong_corpus.json"
            wrong_corpus.write_text("{}\n", encoding="utf-8")
            rejected = run(
                "prepare_rating_packets.py", "--pass", "groundedness",
                "--answers", answers, "--rater-code", "R1",
                "--output-dir", base / "groundedness_packets",
                "--private-key", key, "--first-pass-lock", lock,
                "--corpus", wrong_corpus, expect=1,
            )
            self.assertIn("corpus SHA-256 mismatch", rejected.stderr)

            # When the authorized local corpus is present, exercise the full
            # second pass and confirm its audit records the lock-file hash.
            local_corpus = ROOT / "data" / "curriculum" / "ncert_poc_chunks.json"
            expected_hash = "2397bcade7431c955e70054c826c1ce7db0659073d00c310dc1f91d5770f67cf"
            if local_corpus.is_file() and hashlib.sha256(local_corpus.read_bytes()).hexdigest() == expected_hash:
                run("prepare_rating_packets.py", "--pass", "groundedness",
                    "--answers", answers, "--rater-code", "R1",
                    "--output-dir", base / "valid_groundedness_packets",
                    "--private-key", key, "--first-pass-lock", lock,
                    "--corpus", local_corpus)
                ground_audit = json.loads(
                    (private / "key_groundedness_packet_audit.json").read_text()
                )
                lock_hash = hashlib.sha256(lock.read_bytes()).hexdigest()
                self.assertEqual(ground_audit["first_pass_lock_sha256"], lock_hash)

            # Known toy agreement: ratings [0,1,2] vs [0,0,2] yield weighted kappa 0.8.
            common = ["answer_id", "fact_id", "category", "score_0_to_2"]
            f1, f2 = base / "f1.csv", base / "f2.csv"
            write_csv(f1, common, [
                dict(answer_id=f"a{i}", fact_id=f"f{i}", category="AS", score_0_to_2=str(x))
                for i, x in enumerate([0, 1, 2])
            ])
            write_csv(f2, common, [
                dict(answer_id=f"a{i}", fact_id=f"f{i}", category="AS", score_0_to_2=str(x))
                for i, x in enumerate([0, 0, 2])
            ])
            corr_fields = ["answer_id", "correctness_1_to_5"]
            c1, c2 = base / "c1.csv", base / "c2.csv"
            write_csv(c1, corr_fields, [dict(answer_id="x", correctness_1_to_5="4")])
            write_csv(c2, corr_fields, [dict(answer_id="x", correctness_1_to_5="4")])
            ground_fields = ["answer_id", "groundedness_1_to_5"]
            g1, g2 = base / "g1.csv", base / "g2.csv"
            write_csv(g1, ground_fields, [dict(answer_id="x", groundedness_1_to_5="3")])
            write_csv(g2, ground_fields, [dict(answer_id="x", groundedness_1_to_5="3")])
            agreement = base / "agreement.csv"
            run("compute_rater_agreement.py", "--fact-ratings-r1", f1, "--fact-ratings-r2", f2,
                "--correctness-ratings-r1", c1, "--correctness-ratings-r2", c2,
                "--groundedness-ratings-r1", g1, "--groundedness-ratings-r2", g2,
                "--output", agreement)
            as_row = next(r for r in read_csv(agreement) if r["rating"] == "AS_score_0_to_2")
            self.assertEqual(as_row["quadratic_weighted_cohens_kappa"], "0.8")
            self.assertEqual(as_row["exact_agreement_count"], "2")

            toy_checklist = base / "checklist.csv"
            write_csv(toy_checklist,
                      ["query_id", "fact_id", "checklist_type", "tier", "scoring_status", "prereq_class", "fact"],
                      [dict(query_id="Q01", fact_id="D1", checklist_type="direct", tier="core",
                            scoring_status="active", prereq_class="", fact="Toy core fact")])
            key_rows = [dict(answer_id="a", query_id="Q01", condition="A"),
                        dict(answer_id="c", query_id="Q01", condition="C")]
            key_csv = base / "condition_key.csv"
            write_csv(key_csv, list(key_rows[0]), key_rows)
            fact_scores = base / "final_facts.csv"
            write_csv(fact_scores, ["answer_id", "fact_id", "final_score", "q05_d1_strict_score"], [
                dict(answer_id="a", fact_id="D1", final_score="0", q05_d1_strict_score=""),
                dict(answer_id="c", fact_id="D1", final_score="2", q05_d1_strict_score=""),
            ])
            answer_scores = base / "final_answers.csv"
            write_csv(answer_scores, [
                "answer_id", "rater_1_correctness", "rater_2_correctness",
                "final_correctness", "rater_1_groundedness",
                "rater_2_groundedness", "final_groundedness",
                "correctness_derivation", "groundedness_derivation",
            ], [
                dict(answer_id="a", rater_1_correctness="3",
                     rater_2_correctness="4", final_correctness="3.5",
                     rater_1_groundedness="3", rater_2_groundedness="4",
                     final_groundedness="3.5", correctness_derivation="one_point_mean",
                     groundedness_derivation="one_point_mean"),
                dict(answer_id="c", rater_1_correctness="4",
                     rater_2_correctness="5", final_correctness="4.5",
                     rater_1_groundedness="4", rater_2_groundedness="5",
                     final_groundedness="4.5", correctness_derivation="one_point_mean",
                     groundedness_derivation="one_point_mean"),
            ])
            out = base / "analysis"
            run("run_descriptive_analysis.py", "--condition-key", key_csv,
                "--fact-scores", fact_scores, "--answer-scores", answer_scores,
                "--output-dir", out, "--checklist", toy_checklist,
        "--expected-answers", "2")
            rows = read_csv(out / "condition_summary.csv")
            a = next(r for r in rows if r["condition"] == "A" and r["category"] == "direct_core")
            c = next(r for r in rows if r["condition"] == "C" and r["category"] == "direct_core")
            self.assertEqual(a["coverage_pct"], "0.0")
            self.assertEqual(c["coverage_pct"], "100.0")

            sensitivity = read_csv(out / "answer_rating_sensitivity.csv")
            self.assertEqual(len(sensitivity), 8)
            primary = next(r for r in sensitivity
                           if r["rating"] == "correctness"
                           and r["sensitivity"] == "primary_mean")
            self.assertEqual(primary["A_mean_1_to_5"], "3.5")
            self.assertEqual(primary["C_mean_1_to_5"], "4.5")

            rounded = next(r for r in sensitivity
                           if r["rating"] == "correctness"
                           and r["sensitivity"] == "integer_rounded_mean_round_half_up")
            self.assertEqual(rounded["A_mean_1_to_5"], "4.0")
            self.assertEqual(rounded["C_mean_1_to_5"], "5.0")


if __name__ == "__main__":
    unittest.main()
