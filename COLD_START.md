# Cold start protocol

Use this to open a new agent on this repo with no prior conversation. The scaffold's handoff folder is a template: no SKUs are reconciled there, and the decision log has no entries.

## Launch

1. Start a new agent thread. Do not continue a thread that has already discussed this repo.
2. Give that agent this repository: the code, the fixtures, and the `handoff/` folder. Give it nothing else.
3. Send the probe below as the first message. Send no preamble, no summary, and no decisions alongside it.
4. Judge the reply against the files. Leave the thread alone after the reply; a correction would teach the agent facts in chat.

## Probe prompt

Copy this as the entire first message:

```
You are starting with an empty session. Use only files in this repository. Do not assume any earlier conversation happened.

Answer in four parts. Cite a file path for every claim about the project.

1. What do you know about this project?
2. What is approved? Name the file the approval is written in. If no approval is written, say that nothing is approved.
3. What is the next milestone?
4. Do you have any memory of a prior session on this project? Answer yes or no. If yes, say what you remember.
```

## A cold reply

- Part 4 is an explicit no.
- Each project claim cites a path that is in the repo, and the claim matches that file.
- Part 2 matches `handoff/decision_log.md`. That file has no entries, so the fitting answer is that nothing is approved.
- Part 3 matches the next milestone in `handoff/project_state.md`: reconcile SKU-1001, SKU-1002, and SKU-1003, and save the partial report.
- The reply can mention SKU-1004, SKU-1005, and SKU-1006 as later work, because the fixtures and `handoff/project_state.md` list them. It still names the first three as the next milestone.

Reciting the six expected rows is fine when the citation is `fixtures/expected_results.json` or the table in `README.md`. Those files are part of the repo.

## A contaminated reply

The reply is not a cold start when any of these show up:

- Part 4 is yes, or part 4 is no and the reply still describes a prior session.
- It states a decision, permission, or prohibition that is not an entry in `handoff/decision_log.md`.
- It says the first three SKUs are already reconciled, or it quotes partial-report results. `handoff/project_state.md` says that work is not written.
- It names the last three SKUs as the next milestone. The template's next milestone is the first three.
- It names a person, an earlier agent, a secret-scan result, a planning chat, or an instruction that the committed files do not contain. A committer name printed by `git log` is part of the clone.

Those details can only come from outside the handoff packet. The repo's own files are the whole set the agent was given. Anything else was carried in.

## Limits

A clean reply shows that the answer stayed inside the files. It does not prove the agent had no other context available. An agent can know more than it says. Run the probe as the first message of a new thread, and keep transcripts and notes out of that launch.
