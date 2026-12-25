# Repository Working Notes

## Scope

This repository packages a reusable vibecoding methodology and one portable Skill:
`vibecoding-kickoff`. It is a cross-repository gate, not a business router.

## Source Of Truth

- Agent behavior is defined in `skills/vibecoding-kickoff/SKILL.md`.
- Conditional detail lives under `skills/vibecoding-kickoff/references/`.
- The delivery-contract template lives under `skills/vibecoding-kickoff/assets/`.
- `README.md` explains installation and adoption; it should not duplicate the Skill body.
- `templates/repo-agents-block.md` is the pointer embedded into target repositories.

## Change Discipline

- Apply `skills/vibecoding-kickoff/SKILL.md` (the `vibecoding-kickoff` gate) to non-trivial changes in this repository as well.
- Keep behavior changes and their validation in the same change.
- Do not embed private repository names, URLs, account names, credentials, or machine paths.

## Verification

```bash
python3 -m unittest discover -s tests -v
```
