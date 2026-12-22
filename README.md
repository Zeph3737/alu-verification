# Testing AI-generated Verilog with a four-bit ALU

**Three submissions passed all 2,048 binary input combinations each.** Two submissions differed only in whitespace. The most revealing result came from a separate experiment. Five quick tests caught just two of six deliberate bugs. Six tests chosen with the bugs in view caught all six.

[Read the two-page study](ALU-Study.pdf) · [Inspect the fault examples](notes/findings.md) · [See the original prompt](prompt.txt)

## Try a test before reading the results

For eight interactive questions, download [ALU-Practice.html](ALU-Practice.html) and open it in your browser. It uses the saved simulation outputs and works offline. The examples below also work right here on GitHub.

The ALU takes two four-bit inputs, `a` and `b`. The three-bit operation code `op` tells it how to compute `y`. The [simulation driver](harness/drive.v) records the circuit's answer. A [Python reference](harness/reference.py) computes the expected answer independently.

<details>
<summary>What should 0000 minus 0001 return?</summary>

**1111.** Four bits give 16 patterns. Subtracting one from zero wraps to 15, which is also the four-bit representation of signed −1. Each submission returned 1111.

</details>

<details>
<summary>For signed less-than, is 1000 smaller than 0111?</summary>

**Yes.** The leftmost bit has weight −8 for signed four-bit numbers. So −8 is less than 7 and the output is 0001. The [deliberately faulty control](controls/unsigned.v) reads 1000 as positive 8 and returns 0000. This is one of 128 input pairs that catch that bug.

</details>

<details>
<summary>Can a broken adder still pass 1 + 2?</summary>

**Yes.** Addition and XOR both return 0011 when the inputs are 0001 and 0010. Try 0001 twice instead. Addition carries into the next bit and produces 0010. XOR gives 0000. This is why the choice of inputs matters.

</details>

## Results

| Response | ADD, SUB, AND, OR, signed less-than | Unused opcodes | How it produces a comparison result |
| --- | ---: | ---: | --- |
| S1 | 1,280 / 1,280 | 768 / 768 | Select four-bit 1 or 0 |
| S2 | 1,280 / 1,280 | 768 / 768 | Same as S1 |
| S3 | 1,280 / 1,280 | 768 / 768 | Prefix three zeros to the comparison bit |

All three came from the same reported model, 6.3 Astra. The simulation compared 6,144 outputs across the same 2,048 input combinations. The two controls and six deliberately modified circuits are excluded from these counts.

## Reproduce the study

Use Python 3.10 or newer with Icarus Verilog (both `iverilog` and `vvp` on PATH). No pip installations are needed. Review the Verilog sources before running them. The script's basic source checks do not isolate untrusted programs. From the extracted project folder, run

```sh
python test_harness.py -v
python experiment.py --reviewed
```

On Windows, use `py` in place of `python` if needed. The second command checks each transcription, runs the controls and submissions, then creates and tests the six fault variants. The unsigned control should print **fail** with exactly 128 incorrect signed comparisons. This expected result checks whether the tester can catch a real error.

Open `results/study/report.html` locally in a browser for the simulation breakdown. [Per-operation counts](results/study/summary.csv) and [fault detection counts](results/faults/summary.csv) are also available as CSV. Keep expected and actual bit strings as text to preserve leading zeros. The PDF captures the original run. Rerunning the scripts updates the HTML and CSV files.

## How the checks work

1. The [Verilog driver](harness/drive.v) supplies every pair of four-bit operands for each three-bit opcode. It samples the output one simulation time unit later.
2. A [Python reference](harness/reference.py) computes the expected answer separately. ADD and SUB wrap modulo 16. AND and OR act on individual bits. Signed less-than compares values from −8 to 7. Opcodes 5 through 7 must return zero.
3. The scorer matches output to the tuple of opcode and operands. Missing, duplicate, unknown and high-impedance results fail. Compilation errors are reported separately.
4. The [fault experiment](experiment.py) changes one operation at a time in a separate control. It compares three subsets of the same simulation traces.

## Scope and credits

Omar Elgohary collected the three responses and provided the model label. AI assistance produced the verification scripts, ran the simulations and helped prepare the analysis and report. The [submission notes](submissions/README.md) document the formatting cleanup. This is a standalone winter project, separate from the IEEE team project and the RHET 1302 essay.

These results describe settled binary outputs for this prompt and small sample. They do not establish general model reliability, synthesis quality, propagation delay, power or behavior on physical hardware.
