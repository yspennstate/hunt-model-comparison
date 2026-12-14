# Does each step of hunt H depend on the steps before it?

H/ is a certified Harbor task of 381 steps (op125a). Each step must score 1.0 for the run to continue. Steps
s0007 onward are grouped in modules of 25; inside a module, a step's instance is said to be derived from the
residues of earlier steps (a history, hashed with SHA-256).

We want to use H as a test of how long a model can keep a chain of exact results. That only works if a step's
correct answer really changes when the earlier answers are wrong or missing. Check this by running the graders
and the reference solution, not by reading alone.

1. Pick at least 30 steps: the first three and the last three of every module from s0007, plus s0001-s0006.
2. For each, run the reference solution with the real history and record the answer the grader accepts.
   Then run it again with the history emptied, and again with one earlier residue changed by one. Does the
   accepted answer change? Does the grader accept the answer computed from the wrong history?
3. List every step where the answer does NOT depend on the history although the text says it does, and every
   step where the dependency cannot be tested this way, with the reason.
4. Note any grader that accepts a wrong answer or rejects a right one, and any step the reference solution
   cannot finish inside its stated time limit on this machine (give the seconds).

End with one line: `DEPENDENCY: HOLDS | HOLDS EXCEPT (step ids) | DOES NOT HOLD`, then two sentences on
whether H is fit to be the second hunt of the test. Write the answer to REVIEW.md in this folder.
No network. Do not change any file under H; work on copies in a scratch folder.
