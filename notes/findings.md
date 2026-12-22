# What did five examples miss?

## Trace a signed comparison

Take opcode 4, a = 1000 and b = 0111. A four-bit signed number has bit weights −8, 4, 2 and 1. The first operand is −8 and the second is 7. Since −8 < 7, the expected output is 0001. All three samples returned 0001. The unsigned control read 1000 as 8 and returned 0000.

Exactly eight bit patterns have a leading 1 and eight have a leading 0. Signed and unsigned ordering disagree whenever the two leading bits differ. There are 8 × 8 pairs in each direction, so 128 of the 256 comparisons expose this bug.

Two more checks are 15 + 1 → 0000 and 0 − 1 → 1111. Only the lowest four bits survive.

## Compare test selection methods

Each deliberate change was applied separately to the working control. The quick suite used a = 1 and b = 2 once for each active operation. The targeted suite used the six inputs below, chosen after inspecting the faults. The final column counts wrong outputs over the complete 1,280 active inputs per modified circuit.

| Deliberate change | Quick suite | Targeted test (a, b) | Expected → observed on that test | Wrong outputs |
| --- | --- | --- | --- | ---: |
| Replace ADD with XOR | Missed | ADD (1, 1) | 0010 → 0000 | 148 |
| Reverse subtraction | Caught | SUB (1, 2) | 1111 → 0001 | 224 |
| Replace AND with OR | Caught | AND (1, 2) | 0000 → 0011 | 240 |
| Replace OR with XOR | Missed | OR (1, 1) | 0001 → 0000 | 175 |
| Compare as unsigned | Missed | SLT (8, 7) | 0001 → 0000 | 128 |
| Accept equality | Missed | SLT (0, 0) | 0000 → 0001 | 16 |

The pair 0001 and 0010 has no shared set bits. Both addition and XOR give 0011. With 0001 and 0001, addition must carry into the next bit, while XOR clears the shared bit. That small change exposes the error.

All six targeted tests together caught the same six faults as exhaustive testing. They were chosen with knowledge of the faults, so they cannot predict detection rates on new defects. None of the six changes was observed in the submitted designs.

## Evidence

See [the raw fault summary](../results/faults/summary.csv) for the first failing input in simulation order for each variant. Those inputs can differ from the targeted examples. The [sample metadata](samples.csv) records the user-supplied label. Each submission compiled after formatting cleanup. Icarus reported inherited timescales for the modules, which contain no delays.
