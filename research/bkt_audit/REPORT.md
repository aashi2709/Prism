# BKT Implementation Comparison

## Objective

Compare the existing PRISM legacy BKT implementation
against a standard BKT implementation that applies
the learning transition after both correct and
incorrect observations.

## Configuration

- Initial mastery: 0.30
- Learning rate: 0.20
- Slip probability: 0.10
- Guess probability: 0.20
- Response sequences: 4
- Attempts per sequence: 10
- Total simulated observations: 40

## Results

| Response pattern | Legacy BKT | Standard BKT |
|---|---:|---:|
| Consistently correct | 1.0000 | 1.0000 |
| Consistently incorrect | 0.0000 | 0.2286 |
| Alternating | 0.1385 | 0.5763 |
| Mixed | 0.8392 | 0.9553 |

## Interpretation

Both implementations produce identical updates for
correct responses under the tested configuration.

They differ after incorrect responses because the
standard implementation applies the learning
transition after every observation.

The largest final difference occurs in the
alternating response sequence.

## Limitations

- These are deterministic illustrative sequences.
- No real learner data was used.
- No ground-truth mastery labels were available.
- No predictive accuracy comparison was performed.
- The experiment does not establish that either
  implementation is more accurate.

## Conclusion

The experiment demonstrates that the learning
transition assumption materially affects estimated
mastery.

Both implementations are retained for subsequent
evaluation. The original PRISM implementation
remains unchanged.
