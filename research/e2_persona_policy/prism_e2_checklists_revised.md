# PRISM E2: Checklist Set v3.4

> **DRAFT / CONDITIONAL 22-QUERY E2 PILOT; NOT FROZEN.** Mathematics source-page checks and Science Chapter 10 source-page checks are documented in the audit notes. For this paper, Science Chapter 9 checklist facts are treated as verified against the corpus extract only: the Chapter 9 PDF hash and the specified spot-checks were not available for this review. Q39 EXT1 is external to NCERT and is not scored. Pending classification candidates are excluded with reason `PENDING_CLASSIFICATION`. Not frozen and not for answer generation.

This Markdown file is the source of truth. `prism_e2_checklists_v3.4.csv` contains the same checklist facts plus source-page and verification metadata. Decisions are logged in `prism_e2_decision_log_v3.4.md`.

## Counts (computed from the data)

| Measure | Count | Queries |
|---|---|---|
| Queries in conditional pilot | 22 | Q01, Q02, Q03, Q05, Q06, Q07, Q15, Q18, Q21, Q22, Q23, Q24, Q27, Q28, Q31, Q33, Q34, Q35, Q36, Q37, Q38, Q39 |
| Primary prerequisite metric (AS facts) | 13 | Q01, Q02, Q07, Q18, Q21, Q22, Q27, Q28, Q31, Q33, Q34, Q38, Q39 |
| Exploratory remediation metric (RS facts) | 3 | Q07, Q37, Q39 |
| Any scored prerequisite (AS or RS) | 14 | Q01, Q02, Q07, Q18, Q21, Q22, Q27, Q28, Q31, Q33, Q34, Q37, Q38, Q39 |
| Prerequisite-classification candidates excluded | 3 | Q27 P3, Q35, Q36 (`PENDING_CLASSIFICATION`) |
| No scored prerequisite, classified | 6 | Q03, Q05, Q06, Q15, Q23, Q24 |
| Prerequisite fact rows by class | | AS 16 (including Q34 P3 excluded pending chunk mapping), RS 4, BG 1, OV 4, merged duplicates (DUP) 4, excluded pending classification 1 |
| Row statuses | | active 104, active_override 4, active_exploratory 4, pending_verification 0, pending_rater_review 0, excluded 14 |

| Query | Core direct | Optional direct | AS | RS | Excluded pending classification fact rows |
|---|---|---|---|---|---|
| Q01 | 3 | 2 | 1 | 0 | 0 |
| Q02 | 3 | 1 | 1 | 0 | 0 |
| Q03 | 2 | 1 | 0 | 0 | 0 |
| Q05 | 2 | 3 | 0 | 0 | 0 |
| Q06 | 3 | 1 | 0 | 0 | 0 |
| Q07 | 2 | 3 | 1 | 1 | 0 |
| Q15 | 4 | 0 | 0 | 0 | 0 |
| Q18 | 2 | 2 | 1 | 0 | 0 |
| Q21 | 3 | 1 | 1 | 0 | 0 |
| Q22 | 1 | 1 | 1 | 0 | 0 |
| Q23 | 2 | 1 | 0 | 0 | 0 |
| Q24 | 2 | 1 | 0 | 0 | 0 |
| Q27 | 7 | 1 | 2 | 0 | 1 |
| Q28 | 4 | 1 | 1 | 0 | 0 |
| Q31 | 3 | 1 | 1 | 0 | 0 |
| Q33 | 6 | 1 | 2 | 0 | 0 |
| Q34 | 2 | 1 | 2 | 0 | 0 |
| Q35 | 4 | 0 | 0 | 0 | 0 |
| Q36 | 3 | 0 | 0 | 0 | 0 |
| Q37 | 3 | 1 | 0 | 2 | 0 |
| Q38 | 2 | 2 | 1 | 0 | 0 |
| Q39 | 2 | 2 | 1 | 1 | 0 |

## Rules

- **R1 Prerequisite classes.** A prerequisite fact comes from a prerequisite-only chunk and is assigned exactly one class. **AS** (answer-supporting): a direct fact uses a term, quantity, convention or mechanism that it introduces. **RS** (remediation-supporting): not AS and not OV, but a concept the target builds on, such that a learner lacking it would likely be unable to follow or apply the correct direct answer. **BG** (background): topically adjacent only. **OV** (overlap): restates a direct fact or answers the query. Ties: AS vs RS → RS; RS vs BG → BG. Two facts stating one concept are merged (`DUP` marks the merged-away fact; it is not a class). Two raters classify independently from the curriculum and source text only, before any answer exists; the supervisor resolves disagreements and the disagreement is logged. No reclassification after any system output is seen.
- **R2 Mapping override.** A prerequisite-only chunk is promoted to direct evidence only if the query would otherwise have no direct facts. Only Q18 qualifies (E2-only; shared retrieval mapping unchanged).
- **R3 Tiers (direct facts).** `core` = the answer would be incomplete for the query as phrased without it. `optional` = verification steps, terminology, special cases, mechanism beyond what was asked. Prerequisite facts are `scored` (AS) or `scored_exploratory` (RS).
- **R4 Scale.** 0 = absent; 1 = mentioned but not adequately explained; 2 = correctly explained. Compound fact: 2 = every component, 1 = some, 0 = none. A fact contradicted anywhere in the answer scores 0 and the contradiction is logged as an error. **Focus-row exception:** for Q27 object-at-F and Q33 object-at-F₁, size/nature labels are not checklist facts; do not score or penalise those labels solely for being present. Log them separately as unscored extra claims. The optional “image would not be formed” fact is scored independently; an explicit statement that the NCERT table says an image is formed is a contradiction of that optional fact.
- **R5 Aggregation.** Per query: sum / (2 × active facts in that list). Primary direct metric = core facts. Sensitivity = all active direct facts. Primary prerequisite metric = AS facts. RS facts form a separate exploratory metric. Direct, AS and RS are never pooled. Macro-average over queries is primary; pooled is secondary. An empty list excludes the query from that metric (no imputed score) and n is reported.
- **R6 Content outside the checklist.** An alternative expression of a listed fact is handled by R8 and earns that fact's credit. Otherwise: `source_extra` (in the chunks, not on the checklist): no credit, no penalty, logged. `external_correct` (not in NCERT, verifiably correct): no credit or penalty in the primary score, counted as a secondary measure. `unsupported` (cannot be verified): logged, not an error. `error` (contradicts the source or established maths/physics): logged per answer, reported as an error rate.
- **R7 Clusters.** Eight clusters fixed from shared chapters and passages before any answer exists: Distance formula: Q02, Q21, Q22; Section formula: Q03, Q23, Q24; Quadratic equations: Q01, Q15, Q18; Spherical mirrors: Q27, Q28; Refraction and refractive index: Q05, Q31; Lenses: Q06, Q33, Q34; Human eye: Q07, Q35, Q36, Q37; Prism and dispersion: Q38, Q39.
- **R8 Equivalent forms.** Facts are matched by meaning, not wording. A listed fact accepts synonyms, algebraically or definitionally equivalent forms, and reversed order where stated in its `Accept also` line. Equivalent forms earn that fact's credit once; giving several forms earns no extra credit. An incorrect version (e.g. an inverted ratio, the mirror formula for a lens) scores 0 on that fact and is logged as an error. Equivalence applies to the same fact only; a different fact not on the list is handled by R6.
- **R9 Q39 causal flag.** Q39's checklist is observation-only. For every Q39 answer a rater records a secondary flag: `causal_correct` (consistent with EXT1), `causal_incorrect`, `circular` (e.g. "because different colours bend differently"), or `none`. It is never added to the core score.
- **R10 Conditional pilot analysis (Option A).** Retain the 22-query informative subset; do not expand to all 40 queries for this E2 run. The inclusion rule is treatment-output-dependent: a query was retained only if combined condition C returned at least one prerequisite passage. Therefore, all E2 results are conditional on this selection rule and cannot estimate overall performance across the 40-query benchmark or establish general effectiveness. Report paired descriptive differences, per-query and per-cluster results, cluster counts, and leave-one-cluster-out descriptions. Do not use confirmatory p-values or confidence intervals, and do not make effectiveness claims. For the primary analysis, retain one successful generation per query-condition. Do not average multiple generations. Any same-seed reruns or different-seed probes are diagnostic only, must be logged separately, and must not be included in the primary scoring dataset. The 18 excluded queries may be described as not meeting the informative-sample eligibility criterion (C returned no prerequisite passage); they are not silently added to the E2 answer sample.
- **R11 Pre-specified sensitivity analyses.** (a) core only vs all active direct facts; (b) with vs without Q18 override (without = exclude Q18); (c) Q05 strict D1 (speed form only); (d) with vs without Q39; (e) AS only vs AS plus RS (exploratory); (f) Q27 P3 included vs excluded only if two-rater classification is completed before generation; Q34 P3 is excluded for this run pending exact mapping; (g) Q22 reported but flagged (one core fact).

Status values: `active`, `active_override`, `active_exploratory` (RS, secondary only), `pending_verification` (source support unresolved; not scored), `pending_rater_review` (source supported but classification unresolved; not scored), `excluded`. Q27 P3 is excluded with reason `PENDING_CLASSIFICATION`; Q34 P3 is excluded with reason `PENDING_CHUNK_MAPPING`. Q35/Q36 prerequisite-classification candidates are excluded at query level with reason `PENDING_CLASSIFICATION`; no candidate facts are included in the scoring checklist. Reactivation requires a recorded protocol deviation. Reason codes: BG, OV, DUP, E2-OVR, PENDING_CHUNK_MAPPING, PENDING_CLASSIFICATION.

## Historical source-extract verification status (v3.1; superseded by the PDF audit below)

This section records the extract-only checks performed for v3.1. The current per-query source status is given in **Original NCERT PDF verification status** above. The original-PDF check was subsequently extended to Science Chapter 10; see the v3.3/v3.4 addenda below. This historical extract-only section is not the current status authority.

- Verified and activated: Q05 D5 (00114), Q07 D5 (00159-00160), Q15 D4 (00026), Q18 D4 (00035), Q27 D6 (00086), Q27 D7 (00086, reworded), Q27 P3 (00074, 00077-00078), Q28 D5 (00085, reworded), Q33 D5 (00131), Q33 D6 (00131, reworded), Q39 D4 (00176).
- Excluded as duplicates: Q03 D4 and Q23 D4; D2 already expresses the endpoint weighting.
- Excluded from this E2 run and not scored: Q34 P3. Chunk 00137 says to use appropriate signs but does not explicitly state the specific negative sign claim for `u`; future inclusion requires exact mapping and a reviewed checklist revision.
- All other checklist rows remain draft and still require full wording/source review against the original PDFs.


## Original NCERT PDF verification status (2026-12-06)

The printed page numbers below refer to the page numbers shown in the NCERT books, not the PDF viewer page index. Checklist wording and scoring rules were not changed in this audit.

| Query | Source | Printed NCERT pages | Status |
|---|---|---:|---|
| Q01 | Mathematics, Chapter 4 | 39, 42–44 | Verified against uploaded NCERT PDF, Reprint 2026–27 |
| Q02, Q21, Q22 | Mathematics, Chapter 7 | 99–102 | Verified against uploaded NCERT PDF, Reprint 2026–27 |
| Q03, Q23, Q24 | Mathematics, Chapter 7 | 107–109 | Verified against uploaded NCERT PDF, Reprint 2026–27 |
| Q15 | Mathematics, Chapter 4 | 38 | Verified against uploaded NCERT PDF, Reprint 2026–27 |
| Q18 | Mathematics, Chapter 4 | 39, 42 | Verified against uploaded NCERT PDF, Reprint 2026–27 |
| Q05 | Science, Chapter 9 | 147–149 | Printed page refs retained; this paper treats verification as corpus-extract-only (no PDF hash or spot-check in this review) |
| Q06 | Science, Chapter 9 | 157 | Printed page refs retained; this paper treats verification as corpus-extract-only (no PDF hash or spot-check in this review) |
| Q27, Q28 | Science, Chapter 9 | 135–139 | Printed page refs retained; this paper treats verification as corpus-extract-only (no PDF hash or spot-check in this review) |
| Q31 | Science, Chapter 9 | 145–147 | Printed page refs retained; this paper treats verification as corpus-extract-only (no PDF hash or spot-check in this review) |
| Q33 | Science, Chapter 9 | 150–152 | Printed page refs retained; this paper treats verification as corpus-extract-only (no PDF hash or spot-check in this review) |
| Q34 | Science, Chapter 9 | 142, 155–157 | Main checklist facts are treated as corpus-extract-only for this paper. P3 is excluded with reason PENDING_CHUNK_MAPPING. |
| Q07, Q35, Q36, Q37, Q38, Q39 | Science, Chapter 10 | 161–167 | Verified against uploaded `jesc110.pdf`, Reprint 2026–27; exact chunk-ID provenance remains a separate check. |

**Historical note:** this paragraph described the status before `jesc110.pdf` was uploaded and inspected. It is superseded by the v3.3/v3.4 Chapter 10 verification addendum below.

### Specific findings

- **Q05 R8:** The corpus extract contains Snell's law as `sin i / sin r = constant` and identifies that constant as the relative refractive index (printed p.147). It separately defines the speed ratio `v₁/v₂` (p.148). The R8 alternative form is supported, subject to the stated medium convention. The absolute refractive index formula defines `c` as the speed of light in air (p.148); the text also says air speed is marginally less than vacuum (p.148).
- **Q27 D6/D7 and Q33 D5/D6:** The corpus extract supports the infinity and focus rows. At the focus, the table states that the image position is at infinity and that an image would not be formed; no size or nature is specified. The v3.1 rewording correctly avoids scoring unsupported size/nature claims.
- **Q27 P3:** `R = 2f` is stated for spherical mirrors of small aperture (printed p.137). It remains unscored pending independent rater classification.
- **Q34 P3:** NCERT says lens sign conventions use the same distance-sign rules as spherical mirrors, with measurements taken from the optical centre (p.155); the mirror convention places the object to the left and assigns leftward distances negative (p.142). This supports the inference, but the corresponding prerequisite chunk is not explicitly mapped in the current evidence packet. It is confirmed excluded from scoring and E2 evidence selection for this run with reason `PENDING_CHUNK_MAPPING`; do not reactivate it without exact mapping and a reviewed checklist revision.
- **Q03 D4 and Q23 D4:** the section formula on p.107 already encodes the endpoint weighting; the duplicate rows remain excluded.

### Verification boundary

This remains a partial audit of the full checklist. The source-page checks cover the listed query groups, but exact corpus chunk-ID provenance has not been independently re-audited for every row. The current status is summarised in the v3.4 addendum.

## Query checklists

### Q01: How can a quadratic equation be solved by factorisation?

_NCERT printed page references: 39, 42, 42–43, 43, 43–44_

**Direct checklist (scored)**
- **D1** [optional] A root is a value that, when substituted for the variable, makes the quadratic equation true. *(Source chunks: 00035)*
- **D2** [core] A quadratic polynomial can be factorised by splitting its middle term. *(Source chunks: 00036)* — Accept also (R8): Finding two numbers whose sum is b and product is ac, then rewriting bx accordingly, is the same method. [basis: mathematical equivalence]
- **D3** [core] The factorised polynomial is written as a product of two linear factors equal to zero. *(Source chunks: 00036)*
- **D4** [core] Each linear factor is set equal to zero and the resulting linear equations are solved to obtain the roots. *(Source chunks: 00037)*
- **D5** [optional] The obtained roots can be checked by substituting them into the original equation. *(Source chunks: 00037-00038)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A quadratic equation has the standard form ax² + bx + c = 0, where a, b and c are real numbers and a ≠ 0; it is obtained by setting a polynomial of degree two equal to zero. *(Source chunks: 00029)* — _Merged with former P2 (same concept)._

**Excluded (audit trail; not scored)**
- **P2** [scored] A quadratic equation is an equation obtained by setting a polynomial of degree two equal to zero. *(Source chunks: 00029)* `DUP` — _Merged into P1; NCERT printed p.166._ _(prerequisite)_

---
### Q02: How do you find the distance between two points?

_NCERT printed page references: 101–102, 102, 99_

**Direct checklist (scored)**
- **D1** [core] For two points P(x₁,y₁) and Q(x₂,y₂), the horizontal and vertical separations are represented by the coordinate differences x₂−x₁ and y₂−y₁. *(Source chunks: 00051)* — _Grading: accept signed or absolute coordinate differences (squared in the formula)._
- **D2** [core] A right triangle can be constructed using these horizontal and vertical separations as its perpendicular sides. *(Source chunks: 00050-00051)*
- **D3** [core] Applying Pythagoras gives PQ = √[(x₂−x₁)² + (y₂−y₁)²]. *(Source chunks: 00051-00052)* — Accept also (R8): (x₁−x₂) in place of (x₂−x₁); squared form PQ² = (x₂−x₁)² + (y₂−y₁)²; any symbol for the distance. [basis: mathematical equivalence]
- **D4** [optional] Distance is non-negative, so the positive square root is taken. *(Source chunks: 00052)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A point in the plane is located using a pair of coordinate axes; its x-coordinate is its distance from the y-axis and its y-coordinate is its distance from the x-axis. *(Source chunks: 00045)* — _Merged with former P2 (same concept)._

**Excluded (audit trail; not scored)**
- **P2** [scored] The x-coordinate is the distance from the y-axis, and the y-coordinate is the distance from the x-axis. *(Source chunks: 00045)* `DUP` — _Merged into P1; NCERT printed p.166._ _(prerequisite)_

---
### Q03: What is the section formula used for?

_NCERT printed page references: 107_

_Query note: Prerequisite list empty. Distance-formula passages classified BG._

**Direct checklist (scored)**
- **D1** [core] The section formula finds the coordinates of a point that divides a line segment joining two given points internally in a specified ratio. *(Source chunks: 00060-00061)*
- **D2** [core] For A(x₁,y₁), B(x₂,y₂), and PA:PB = m₁:m₂, the coordinates are ((m₁x₂+m₂x₁)/(m₁+m₂), (m₁y₂+m₂y₁)/(m₁+m₂)). *(Source chunks: 00061)* — Accept also (R8): Ratio k:1 form: ((kx₂+x₁)/(k+1), (ky₂+y₁)/(k+1)); weights m₁/(m₁+m₂) form. [basis: mathematical equivalence]
- **D3** [optional] The midpoint is the special case in which the segment is divided in the ratio 1:1. *(Source chunks: 00062)*

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

**Excluded (audit trail; not scored)**
- **D4** [optional] For PA:PB = m₁:m₂, m₁ multiplies the coordinates of endpoint B and m₂ those of A. *(Source chunk: 00061)* `DUP` — _Same weighting is already expressed in D2; retained for audit trail, not scored._ _(direct)_

---
### Q05: What is the refractive index?

_NCERT printed page references: 147, 147–148, 148, 149_

_Query note: Prerequisite list empty: 00113 (Snell's ratio) is overlap evidence (OV). Its content is accepted as an equivalent form of D1 under R8 (decision D-17). Sensitivity: strict D1 (speed form only)._

**Direct checklist (scored)**
- **D1** [core] The relative refractive index of medium 2 with respect to medium 1 is the speed of light in medium 1 divided by its speed in medium 2. *(Source chunks: 00115)* — Accept also (R8): n₂₁ = v₁/v₂ OR n₂₁ = sin i / sin r (i in medium 1, r in medium 2). Either form earns full credit; giving both earns no extra. An inverted ratio is logged as an error. [basis: Snell form: chunk 00113 (prerequisite-only chunk; wording NOT verified)]
- **D2** [core] The absolute refractive index of a medium is n = c/v, where c is the speed of light in air/vacuum (the source treats the two as approximately equal) and v is the speed of light in the medium. *(Source chunks: 00116,00118-00119)* — _Reworded. Grading: accept "vacuum" or "air" for c. Wording of 00118–00119 unverified._
- **D3** [optional] A medium with a larger refractive index is optically denser than one with a lower refractive index. *(Source chunks: 00117)*
- **D4** [optional] Light travels more slowly in an optically denser medium than in an optically rarer medium. *(Source chunks: 00117)*
- **D5** [optional] The refractive index of a medium indicates the extent of change in direction of light for a given pair of media. *(Source chunk: 00114)* _(direct)_

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

**Excluded (audit trail; not scored)**
- **OV1** [scored] Snell's law: sin(i)/sin(r) is constant for a given pair of media and is identified as the relative refractive index. *(Source chunks: 00113)* `OV` — _Answer-bearing prerequisite chunk. Kept in the evidence record; not scored in either list._ _(prerequisite)_

---
### Q06: What is the power of a lens?

_NCERT printed page references: 155, 157_

_Query note: P1 (lens formula) classified BG; no AS or RS fact._

**Direct checklist (scored)**
- **D1** [core] Lens power expresses the degree of convergence or divergence of light rays achieved by the lens. *(Source chunks: 00143)*
- **D2** [core] The power of a lens is the reciprocal of its focal length: P = 1/f. *(Source chunks: 00143)* — Accept also (R8): f = 1/P; P = 1/f with f in metres. [basis: mathematical equivalence]
- **D3** [core] The SI unit is the dioptre (D); when focal length is in metres, power is expressed in dioptres. *(Source chunks: 00144)*
- **D4** [optional] The power of a convex lens is positive and the power of a concave lens is negative. *(Source chunks: 00144)*

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

**Excluded (audit trail; not scored)**
- **P1** [scored] The lens formula relates object distance (u), image distance (v), and focal length (f) for a spherical lens. *(Source chunks: 00138)* `BG` — _No direct fact uses u, v or the lens formula._ _(prerequisite)_

---
### Q07: What is power of accommodation of the human eye?

_NCERT printed page references (verified against uploaded Science Chapter 10 PDF, Reprint 2026–27): 161, 162_

_Query note: P2 split: cornea clause RS, lens-adjustment clause OV._

**Direct checklist (scored)**
- **D1** [core] Ciliary muscles change the curvature of the eye lens, thereby changing its focal length. *(Source chunks: 00158)*
- **D2** [optional] When ciliary muscles are relaxed, the lens becomes thinner and its focal length increases, helping focus distant objects. *(Source chunks: 00158)*
- **D3** [optional] When ciliary muscles contract, the lens becomes thicker and its focal length decreases, helping focus nearby objects. *(Source chunks: 00158)*
- **D4** [core] Accommodation is the ability of the eye lens to adjust its focal length. *(Source chunks: 00158-00159)*
- **D5** [optional] A normal eye can see objects clearly between the near point (about 25 cm) and the far point (infinity). *(Source chunks: 00159-00160)* _(direct)_

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] The eye's lens system forms an image on the light-sensitive retina. *(Source chunks: 00155)*

**Prerequisite, remediation-supporting (RS; exploratory)**
- **P2** [scored_exploratory] Most refraction of light entering the eye occurs at the cornea. *(Source chunks: 00156)* — _First clause of former P2. Reclassified OV→RS in v3 (D-19)._

**Excluded (audit trail; not scored)**
- **P3** [scored] The crystalline lens provides finer focal-length adjustment to focus objects on the retina. *(Source chunks: 00156)* `OV` — _Second clause of former P2; restates D1/D4. Excluded._ _(prerequisite)_

---
### Q15: How can a real-life area problem be converted into a quadratic equation?

_NCERT printed page references: 38_

_Query note: Prerequisite list empty. Mapped prerequisite passages (roots, factorisation, discriminant) are downstream topics, classified BG._

**Direct checklist (scored)**
- **D1** [core] Represent an unknown dimension with a variable and express the other dimension using the relationship given in the problem. *(Source chunks: 00025)*
- **D2** [core] Express the area as the product of the two dimensions. *(Source chunks: 00025-00026)*
- **D3** [core] Set the algebraic area expression equal to the given area and rearrange into the form polynomial = 0. *(Source chunks: 00025-00026)* — _Reworded ("zero-equals-polynomial" corrected)._
- **D4** [core] The resulting equation is identified as a quadratic equation. *(Source chunk: 00026)* _(direct)_

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

---
### Q18: What does it mean for a number to be a root of a quadratic equation?

_NCERT printed page references: 39, 42_

_Query note: E2 override applied (decision D-02). Under the shared mapping this query has no direct facts._

**Direct checklist (scored)**
- **D1** [core] A real number α is a root of ax² + bx + c = 0 when aα² + bα + c = 0. *(Source chunks: 00035)* `E2-OVR` — Accept also (R8): "x = α satisfies the equation" or "α makes the left-hand side zero". [basis: definitional equivalence] — _E2-only override: 00035 treated as direct evidence. Shared retrieval mapping unchanged._
- **D2** [core] A root is also called a solution of the equation; it is a value that satisfies the equation. *(Source chunks: 00035)* `E2-OVR` — _E2-only override: 00035 treated as direct evidence. Shared retrieval mapping unchanged._
- **D3** [optional] The roots of the quadratic equation are the zeroes of the corresponding quadratic polynomial. *(Source chunks: 00035)* `E2-OVR` — _E2-only override: 00035 treated as direct evidence. Shared retrieval mapping unchanged._
- **D4** [optional] A quadratic equation can have at most two roots. *(Source chunk: 00035)* _(direct)_

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A quadratic equation has the standard form ax² + bx + c = 0, where a, b and c are real numbers and a ≠ 0; it is obtained by setting a polynomial of degree two equal to zero. *(Source chunk: 00029)* `E2-OVR` — _E2-only override: 00029 treated as prerequisite evidence; shared retrieval mapping unchanged._ _(prerequisite)_

---
### Q21: How is the distance formula derived using the Pythagorean theorem?

_NCERT printed page references: 101–102, 102, 99_

**Direct checklist (scored)**
- **D1** [core] For two coordinate points, construct a right triangle whose horizontal and vertical legs are the differences in their x- and y-coordinates. *(Source chunks: 00050-00051)*
- **D2** [core] The legs have lengths x₂−x₁ and y₂−y₁ (using magnitudes for lengths). *(Source chunks: 00051)*
- **D3** [core] Apply Pythagoras: PQ² = (x₂−x₁)² + (y₂−y₁)². *(Source chunks: 00051-00052)* — Accept also (R8): Same as Q02 D3: either order of subtraction; PQ² form accepted. [basis: mathematical equivalence]
- **D4** [optional] Take the positive square root to obtain the distance formula. *(Source chunks: 00052)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A point in the plane is located using a pair of coordinate axes; its x-coordinate is its distance from the y-axis and its y-coordinate is its distance from the x-axis. *(Source chunks: 00045)* — _Merged with former P2 (same concept)._

**Excluded (audit trail; not scored)**
- **P2** [scored] A point's coordinates describe its distances from the coordinate axes. *(Source chunks: 00045)* `DUP` — _Merged into P1; NCERT printed p.166._ _(prerequisite)_

---
### Q22: How is the distance of a point from the origin calculated using its coordinates?

_NCERT printed page references: 102, 99_

_Query note: Only one core fact; core score takes values 0, 0.5, 1._

**Direct checklist (scored)**
- **D2** [core] For P(x,y), its distance from the origin O(0,0) is OP = √(x²+y²). *(Source chunks: 00052)* — Accept also (R8): OP² = x² + y²; |OP| or d for the distance. [basis: mathematical equivalence] — _Folds former D1 (origin = (0,0))._
- **D3** [optional] This result follows by applying Pythagoras to the horizontal and vertical coordinate distances; distance is non-negative. *(Source chunks: 00049-00052)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A point is located using coordinate axes, with x- and y-coordinates measured relative to those axes. *(Source chunks: 00045)*

**Excluded (audit trail; not scored)**
- **D1** [core] The origin has coordinates (0,0). *(Source chunks: 00052)* `DUP` — _Trivial; folded into D2._ _(direct)_

---
### Q23: How do we find the coordinates of a point dividing a line segment in a given ratio?

_NCERT printed page references: 107, 108_

_Query note: Prerequisite list empty. Distance-formula passages classified BG._

**Direct checklist (scored)**
- **D1** [core] For endpoints A(x₁,y₁) and B(x₂,y₂), the section formula gives the coordinates of an internal division point P when PA:PB = m₁:m₂. *(Source chunks: 00060-00061)*
- **D2** [core] The x-coordinate is (m₁x₂ + m₂x₁)/(m₁+m₂), and the y-coordinate is (m₁y₂ + m₂y₁)/(m₁+m₂). *(Source chunks: 00061)* — Accept also (R8): Ratio k:1 form: ((kx₂+x₁)/(k+1), (ky₂+y₁)/(k+1)); weights m₁/(m₁+m₂) form. [basis: mathematical equivalence]
- **D3** [optional] Substitute the endpoint coordinates and the given ratio into the formula to calculate P. *(Source chunks: 00061-00063)*

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

**Excluded (audit trail; not scored)**
- **D4** [optional] For PA:PB = m₁:m₂, m₁ multiplies the coordinates of endpoint B and m₂ those of A. *(Source chunk: 00061)* `DUP` — _Same weighting is already expressed in D2; retained for audit trail, not scored._ _(direct)_

---
### Q24: How can the section formula be used to find an unknown ratio?

_NCERT printed page references: 108, 108–109, 109_

_Query note: Prerequisite list empty. Distance-formula passages classified BG._

**Direct checklist (scored)**
- **D1** [core] Express the coordinates of the known point using the section formula with an unknown division ratio. *(Source chunks: 00063-00064)*
- **D2** [core] Equate the formula's expression for a known coordinate of the point (the source example uses the x-coordinate) to that value and solve for the ratio. *(Source chunks: 00063-00065)* — _Reworded to the general method. Grading: equating either known coordinate is acceptable._
- **D3** [optional] Check that the resulting ratio is consistent with the y-coordinate as well. *(Source chunks: 00064)*

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

---
### Q27: How does the position of an object affect image formation by a concave mirror?

_NCERT printed page references: 135, 136, 137, 138_

_Query note: D6–D8 checked against the six-row concave-mirror table in chunk 00086. The object-at-F position and “image would not be formed” statement are separate facts; size/nature are not scored._

**Direct checklist (scored)**
- **D1** [core] The image's position, size and nature depend on the object's position relative to the pole (P), focus (F) and centre of curvature (C). *(Source chunks: 00083)*
- **D2** [core] For an object beyond C, the image forms between F and C and is diminished, real and inverted. *(Source chunks: 00083-00086)* — Accept also (R8): "smaller than the object" or "reduced" for diminished; "between the focus and the centre of curvature" for between F and C. Same synonym rule for D3–D5, D6, D7. [basis: synonym]
- **D3** [core] For an object at C, the image forms at C and is the same size, real and inverted. *(Source chunks: 00083-00086)*
- **D4** [core] For an object between C and F, the image forms beyond C and is enlarged, real and inverted. *(Source chunks: 00083-00086)*
- **D5** [core] For an object between P and F, the image forms behind the mirror and is enlarged, virtual and erect. *(Source chunks: 00083-00086)*
- **D6** [core] Object at infinity: the image forms at F and is highly diminished (point-sized), real and inverted. *(Source chunk: 00086)* _(direct)_
- **D7** [core] For an object at F, the NCERT table lists the image position as infinity. *(Source chunk: 00086)* _(direct; position only)_
- **D8** [optional] For an object at F, the NCERT table states that an image would not be formed. *(Source chunk: 00086)* _(direct; separate optional fact)_

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A concave mirror has its reflecting surface curved inwards. *(Source chunks: 00072)*
- **P2** [scored] Parallel rays reflected by a concave mirror meet at the principal focus; the distance from pole to focus is the focal length. *(Source chunks: 00076-00077)*

**Pending (not scored)**
- **P3** [excluded; unscored] The centre of curvature C of a concave mirror lies at twice the focal length from the pole (R = 2f). *(Source chunks: 00074, 00077-00078)* `PENDING_CLASSIFICATION` _(prerequisite; source fact retained for audit, class unresolved)_

---
### Q28: Which rays are used to construct spherical mirror ray diagrams?

_NCERT printed page references: 135, 136, 138, 139_

**Direct checklist (scored)**
- **D1** [core] A ray parallel to the principal axis reflects through the focus for a concave mirror, or appears to diverge from the focus for a convex mirror. *(Source chunks: 00085)*
- **D2** [core] A ray passing through the focus of a concave mirror, or directed towards the focus of a convex mirror, reflects parallel to the principal axis. *(Source chunks: 00086)*
- **D3** [core] A ray passing through the centre of curvature of a concave mirror, or directed towards it for a convex mirror, retraces its path after reflection. *(Source chunks: 00087)*
- **D4** [core] A ray striking the pole reflects according to the law of reflection, with angle of reflection equal to angle of incidence. *(Source chunks: 00087-00088)*
- **D5** [optional] The intersection of at least two reflected rays gives the position of the image of a point object. *(Source chunk: 00085)* _(direct)_

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A concave mirror has an inward-curved reflecting surface. *(Source chunks: 00072)*

**Excluded (audit trail; not scored)**
- **P2** [scored] The principal focus is where rays parallel to the principal axis meet after reflection from a concave mirror; focal length is the pole-to-focus distance. *(Source chunks: 00076-00077)* `OV` — _Concave half restates D1 (parallel ray passes through the focus)._ _(prerequisite)_

---
### Q31: What happens to a light ray when it passes through a rectangular glass slab?

_NCERT printed page references: 145, 146–147, 147_

**Direct checklist (scored)**
- **D1** [core] At the air-to-glass interface, the ray bends towards the normal. *(Source chunks: 00109)*
- **D2** [core] At the glass-to-air interface, the ray bends away from the normal. *(Source chunks: 00109-00110)*
- **D3** [core] Because the slab's opposite faces are parallel and the bending is equal and opposite, the emergent ray is parallel to the incident ray but laterally shifted. *(Source chunks: 00110)* — Accept also (R8): "Lateral displacement" or "sideways shift" for laterally shifted. [basis: synonym]
- **D4** [optional] Refraction occurs because the speed of light changes as it enters another transparent medium. *(Source chunks: 00111)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] Refraction is the change in direction of light when it travels obliquely from one transparent medium into another. *(Source chunks: 00103-00105)*

**Excluded (audit trail; not scored)**
- **P2** [scored] The phenomenon is associated with a change in the speed of light between media. *(Source chunks: 00105)* `OV` — _Duplicates D4 (refraction due to change in speed). D4 kept as optional direct._ _(prerequisite)_

---
### Q33: How does a convex lens form images at different object positions?

_NCERT printed page references: 150–151, 151, 152_

_Query note: D5–D7 checked against the six-row convex-lens table in chunk 00131. The object-at-F₁ position and “image would not be formed” statement are separate facts; size/nature are not scored._

**Direct checklist (scored)**
- **D1** [core] When the object is beyond 2F₁, the image forms between F₂ and 2F₂ and is diminished, real and inverted. *(Source chunks: 00130-00131)* — Accept also (R8): Same synonym rule as Q27 for diminished/enlarged and F/2F positions (D1–D6). [basis: synonym]
- **D2** [core] When the object is at 2F₁, the image forms at 2F₂ and is the same size, real and inverted. *(Source chunks: 00131)*
- **D3** [core] When the object is between F₁ and 2F₁, the image forms beyond 2F₂ and is enlarged, real and inverted. *(Source chunks: 00131)*
- **D4** [core] When the object is between F₁ and the optical centre O, the image forms on the object's side and is enlarged, virtual and erect. *(Source chunks: 00131)*
- **D5** [core] Object at infinity: the image forms at F₂ and is highly diminished (point-sized), real and inverted. *(Source chunk: 00131)* _(direct)_
- **D6** [core] For an object at F₁, the NCERT table lists the image position as infinity. *(Source chunk: 00131)* _(direct; position only)_
- **D7** [optional] For an object at F₁, the NCERT table states that an image would not be formed. *(Source chunk: 00131)* _(direct; separate optional fact)_

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A convex lens is thicker in the middle and converges light rays. *(Source chunks: 00120-00121)*
- **P2** [scored] Parallel rays refracted by a convex lens converge at its principal focus; focal length is the distance from the optical centre to the principal focus. *(Source chunks: 00126-00128)*

---
### Q34: What is the lens formula relating object distance, image distance and focal length?

_NCERT printed page references: 142, 155, 155_

_Query note: P3 remains pending; the extract gives a general instruction to apply appropriate signs but does not explicitly state the specific sign claim._

**Direct checklist (scored)**
- **D1** [core] The lens formula is 1/v − 1/u = 1/f. *(Source chunks: 00138)* — Accept also (R8): Rearrangements: 1/f = 1/v − 1/u; 1/v = 1/f + 1/u; 1/u = 1/v − 1/f. The mirror formula 1/v + 1/u = 1/f is NOT equivalent (D1 = 0). [basis: mathematical equivalence] — _Grading: 1/v + 1/u = 1/f is the mirror formula; stating it for a lens scores 0 on D1._
- **D2** [core] Here u is object distance, v is image distance and f is focal length. *(Source chunks: 00138)*
- **D3** [optional] The formula is stated as general for spherical lenses, and the appropriate signs must be used. *(Source chunks: 00138)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] For lenses, distance measurements are taken from the optical centre. *(Source chunks: 00137)*
- **P2** [scored] The focal length of a convex lens is positive and that of a concave lens is negative. *(Source chunks: 00137)*

**Excluded from scoring; retained in audit trail**
- **P3** [excluded for this E2 run; exact mapping pending for possible future inclusion] Under the sign convention, u is negative for a real object on the incident-light side of the lens. _(prerequisite; audit trail only, not scored)_
  - Audit note: chunk 00137 was cited in the earlier draft, but it does not explicitly state the specific claim that u is negative for a real object on the incident-light side. No exact supporting corpus chunk is mapped. NCERT printed pp.142 and 155 support the page-level inference, but do not substitute for the required chunk mapping.

---
### Q35: What are the main parts of the human eye involved in image formation?

_NCERT printed page references (verified against uploaded Science Chapter 10 PDF, Reprint 2026–27): 161_

_Query note: Candidate prerequisite classifications are excluded from this pilot as unscored with reason `PENDING_CLASSIFICATION`; no prerequisite fact from this query enters the 112 eligible facts._

**Direct checklist (scored)**
- **D1** [core] The cornea is the transparent bulge at the front of the eyeball, and most refraction of incoming light occurs at its outer surface. *(Source chunks: 00155-00156)*
- **D2** [core] The crystalline lens provides finer focal-length adjustment to focus objects at different distances on the retina. *(Source chunks: 00156)*
- **D3** [core] The iris controls the size of the pupil, and the pupil regulates the amount of light entering the eye. *(Source chunks: 00156)*
- **D4** [core] The eye lens forms an inverted real image on the retina, which contains light-sensitive cells. *(Source chunks: 00156-00157)*

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

---
### Q36: How does the retina help us see objects?

_NCERT printed page references (verified against uploaded Science Chapter 10 PDF, Reprint 2026–27): 161, 161–162_

_Query note: Candidate prerequisite classifications are excluded from this pilot as unscored with reason `PENDING_CLASSIFICATION`; no prerequisite fact from this query enters the 112 eligible facts._

**Direct checklist (scored)**
- **D1** [core] The eye lens forms an inverted real image of the object on the retina. *(Source chunks: 00156)*
- **D2** [core] The retina is a delicate membrane containing many light-sensitive cells. *(Source chunks: 00156-00157)*
- **D3** [core] When illuminated, these cells generate electrical signals that travel to the brain through the optic nerves; the brain interprets the signals. *(Source chunks: 00157)*

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

---
### Q37: What causes myopia and how is it corrected?

_NCERT printed page references (verified against uploaded Science Chapter 10 PDF, Reprint 2026–27): 162, 163_

_Query note: P1–P2 are RS (exploratory), not AS. No AS fact, so Q37 is outside the primary prerequisite metric._

**Direct checklist (scored)**
- **D1** [optional] Myopia (near-sightedness) allows nearby objects to be seen clearly but distant objects are not seen distinctly. *(Source chunks: 00161-00162)*
- **D2** [core] In a myopic eye, the image of a distant object forms in front of the retina. *(Source chunks: 00162)*
- **D3** [core] Myopia may arise from excessive curvature of the eye lens or elongation of the eyeball. *(Source chunks: 00162)*
- **D4** [core] A concave lens of suitable power corrects myopia by bringing the image back onto the retina. *(Source chunks: 00162)* — Accept also (R8): "Diverging lens" for concave lens. [basis: synonym]

**Prerequisite, answer-supporting (AS; primary)**
- _No scored facts._

**Prerequisite, remediation-supporting (RS; exploratory)**
- **P1** [scored_exploratory] Ciliary muscles can change the curvature of the eye lens and therefore its focal length. *(Source chunks: 00158)* — _Reclassified BG→RS in v3 (D-19): remediation value, not needed to state the direct answer._
- **P2** [scored_exploratory] The eye lens's ability to adjust its focal length is called accommodation. *(Source chunks: 00158-00159)* — _Reclassified BG→RS in v3 (D-19): remediation value, not needed to state the direct answer._

---
### Q38: What is dispersion of white light through a glass prism?

_NCERT printed page references (verified against uploaded Science Chapter 10 PDF, Reprint 2026–27): 166, 166–167, 167_

**Direct checklist (scored)**
- **D1** [core] A glass prism splits incident white light into a band of component colours. *(Source chunks: 00174-00175)*
- **D2** [core] The band of colours is called a spectrum, and the splitting of light into component colours is called dispersion. *(Source chunks: 00175)*
- **D3** [optional] The seven colours are listed in the sequence violet, indigo, blue, green, yellow, orange and red (VIBGYOR). *(Source chunks: 00175)* — Accept also (R8): Either direction (red→violet or violet→red) if the labelled order is consistent. [basis: synonym]
- **D4** [optional] Different colours bend by different angles; red bends least and violet bends most. *(Source chunks: 00176)*

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A triangular prism has inclined refracting surfaces; its shape makes the emergent ray deviate from the incident direction, and this angle is the angle of deviation. *(Source chunks: 00168,00173)* — _Merged with former P2; matches Q39 P1._

**Excluded (audit trail; not scored)**
- **P2** [scored] The prism's shape makes the emergent ray deviate from the incident direction; this angle is called the angle of deviation. *(Source chunk: 00173)* `DUP` — _Merged into P1; NCERT printed p.166._ _(prerequisite)_

---
### Q39: Why do different colours of light bend through different angles in a prism?

_NCERT printed page references (verified against uploaded Science Chapter 10 PDF, Reprint 2026–27): 166, 166–167, 167_

_Query note: OBSERVATION-ONLY checklist: the source describes the observed difference in bending, not its cause. Core score does not measure causal explanation. Secondary causal flag R9 uses EXT1. See D-20._

**Direct checklist (scored)**
- **D1** [core] Different colours of light bend through different angles as they pass through a prism. *(Source chunks: 00176)*
- **D2** [core] Red light bends the least and violet light bends the most. *(Source chunks: 00176)*
- **D3** [optional] The splitting of white light into its component colours is called dispersion. *(Source chunks: 00175-00176)*
- **D4** [optional] Rays of each colour emerge along different paths and thus become distinct. *(Source chunk: 00176)* _(direct)_

**Prerequisite, answer-supporting (AS; primary)**
- **P1** [scored] A prism's inclined refracting surfaces cause the emergent ray to deviate from the incident direction. *(Source chunks: 00168,00173)*

**Prerequisite, remediation-supporting (RS; exploratory)**
- **P2** [scored_exploratory] At the first surface light bends towards the normal on entering glass, and at the second it bends away from the normal on entering air. *(Source chunks: 00172-00173)* — _Reclassified BG→RS in v3 (D-19): remediation value, not needed to state the direct answer._

---


## v3.3 source-verification addendum (2026-12-06)

The uploaded `jesc110.pdf` was inspected directly. It is NCERT Class 10 Science, Chapter 10, *The Human Eye and the Colourful World*, Reprint 2026–27. The following checklist page references were confirmed against the printed page numbers visible in the PDF:

- Q07: printed pages 161–162. Accommodation, ciliary-muscle action, near point (about 25 cm), and far point (infinity) are stated on printed page 162; eye image/retina/cornea details are on page 161.
- Q35: printed page 161. Cornea, crystalline lens, iris, pupil, retina and image formation details appear on page 161.
- Q36: printed pages 161–162. Retinal light-sensitive cells and electrical signals via optic nerves are described across the page 161 text continued on page 162.
- Q37: printed page 163. Myopia, image formation in front of retina, causes (excessive eye-lens curvature or elongated eyeball), and concave-lens correction are stated there.
- Q38–Q39: printed pages 166–167. Prism refraction/deviation is on page 166; dispersion, spectrum, VIBGYOR, and different bending of colours (red least, violet most) are on page 167.

These page references are retained as audit notes, but for the paper Chapter 9 facts are treated as verified against the corpus extract only. Exact source chunk provenance is a separate question. Q27 P3 and Q35/Q36 prerequisite candidates are excluded under `PENDING_CLASSIFICATION`; Q34 P3 remains excluded under `PENDING_CHUNK_MAPPING`. Q39 EXT1 remains an external scientific reference, not an NCERT fact and not a scored checklist item.


## v3.4 decision addendum (2026-12-08)

### Conditional-sample decision (Option A)

E2 retains the existing 22-query sample. Inclusion was conditional on combined retrieval condition C returning at least one prerequisite passage. This is selection on the evaluated condition's output. E2 is therefore a **conditional, descriptive pilot** only. Its paired A-versus-C results describe this selected subset; they do not estimate performance over all 40 benchmark queries and do not establish general effectiveness. The E2 run remains 22 queries × 2 conditions = 44 answers. The other 18 queries are not added to this answer-generation sample. No confirmatory p-values or confidence intervals will be used for this conditional E2 comparison.

### Focus-row scoring clarification

Q27 (object at F) and Q33 (object at F₁) now separate the NCERT table's image-position statement (core) from its “image would not be formed” statement (optional). Image size and real/virtual nature are not checklist facts for these focus cases. Such extra labels are unscored and must not alone be treated as contradictions. The optional no-image fact is scored independently.

### Current unresolved items

- Q27 P3: excluded from this pilot and unscored with reason `PENDING_CLASSIFICATION`; its source fact is retained in the audit trail, but its prerequisite class is unresolved.
- Q34 P3: NCERT page-level inference is supported, but the exact corpus chunk mapping is incomplete. It is confirmed `excluded` from scoring and E2 evidence selection for this run with reason `PENDING_CHUNK_MAPPING`, retained only in the audit trail. Do not reactivate it without an exact supporting chunk and a reviewed checklist revision.
- Q35/Q36: candidate prerequisite classifications are excluded from this pilot and unscored with reason `PENDING_CLASSIFICATION`; no candidate fact contributes to the 112 eligible facts.
- All checklist source wording has page-level support recorded, but exact chunk-ID provenance is not independently re-audited for every row. Supervisor spot-check and ratification remain open.

### Verification metadata

- Chapter 10 source: `jesc110.pdf`, NCERT Class X Science, Chapter 10, *The Human Eye and the Colourful World*, Reprint 2026–27. SHA-256: `c8ed49fa55eedeb9ee5d5fbfa6d02061adb94075e94a32ca9bd16f4caf67c423`. Inspected against printed pp.161–167 on 2026-12-08. Verifier: assistant source audit; independent supervisor spot-check pending.
- Mathematics source files: uploaded NCERT Class X Mathematics PDFs `jemh101.pdf`–`jemh114.pdf` and related `jemh1a1.pdf`, `jemh1a2.pdf`, `jemh1an.pdf`, `jemh1ps.pdf`; Reprint 2026–27. SHA-256 hashes are recorded in the companion decision log.
- Science Chapter 9: for this paper, checklist facts are treated as verified against the corpus extract only. The original PDF SHA-256 and the Q05, Q27/Q33, and Q39 spot-checks were not available for this review; report this source limitation in the paper.

### Mechanical audit

The CSV has been regenerated from the Markdown source of truth after the v3.4 row updates. The Markdown and CSV contain 126 checklist fact rows plus one unscored EXT1 reference row (127 CSV records). Active direct facts comprise 65 core and 27 optional rows, counting active and active_override facts and excluding excluded rows. The source of truth remains this Markdown file. See the companion decision log for row-level change details and verification limits.
