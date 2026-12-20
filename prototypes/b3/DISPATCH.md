# Owner dispatch trial for PNL-APP-003

Install the reviewed workflow on protected default branch main through a
separate reviewed PR. Keep PR 6 pinned at
040426dec633e1c469b71ca36d0e3939d94e9015. Record the reviewed main commit
used for dispatch independently of the run. The two SHAs identify different
code. The trial job checks GitHub's owner and repository IDs, workflow ref
and attempt. It needs no checkout, action dependency, secret or token grants.

1. Work from a trusted copy of the verifier. Obtain the actual proof and the
   canonical model review through their authenticated sources. Verify the
   model's independence, full B3 binding, findings and decision upstream.
   Evidence selected by the candidate and synthetic files are unsuitable
   for operational use. The tool checks the digest linkage only.
2. Run `python3 prototypes/b3/verify_run.py PROOF REVIEW.json`. Show the
   owner the task, PR 6, full head SHA, proof, review and resulting digest.
   The owner personally dispatches the trial on main with that digest.
3. Using existing read access in gh, repeat the command with
   `--run-id RUN_ID --workflow-sha REVIEWED_MAIN_SHA`. The verifier reads
   GitHub REST directly. A successful CI run, an exported response or an
   actor name in user input cannot stand in for the owner's dispatch.

Only the trial marker DRY_RUN_ONLY is supported. A production decision,
the independent GitHub review and the state.py closure path each require
separate evidence or implementation. This patch supplies the trial channel.
