# Your notes, ready to go into the data chain (tier 1)

`import/tier1/` holds 332 of your own records from the knowledge pack, one file each, named by their reference (P1 to P43, N1 to N166, your phone notes, your 2022 recordings, the added note). Left out: Phone #54 and Phone #80 (removed at your request, 24 November 2026), one line of Phone #81 (the same request), and audio A10, which is on hold.

Nothing here is in the chain yet. Only your signature lets it in:

```
python -m wsai data keygen                      # once, if you have no keys/owner.key yet
python -m wsai data init                        # once, if you have no chain yet
python -m wsai data collect --files import/tier1 --tier 1
python -m wsai data status                      # shows the batch id
python -m wsai data prepare  <batch>
python -m wsai data approve  <batch>
python -m wsai data sign     <batch>            # you
python -m wsai data register <batch>
python -m wsai train --chain chain              # the encoder now learns from your notes, not only the 38 seed SIDs
```
