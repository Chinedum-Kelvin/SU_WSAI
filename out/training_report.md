# SID encoder: training report

Corpus data/seed.tsv: 38 SIDs; data chain (not used): 0 registered records. 40 relations found in the corpus (shared source page, one names the other, or linked by the owner). 300 epochs, seed 20261118, 34.1 s on CPU.

Loss: first epoch 4.587, last epoch 0.014.

## Held-out relations (20% of relations hidden during training)

| Ranker | MRR | Recall@5 | Queries |
| --- | --- | --- | --- |
| tfidf | 0.309 | 0.438 | 16 |
| untrained encoder | 0.192 | 0.188 | 16 |
| trained encoder | 0.516 | 0.688 | 16 |
| hybrid (what ask uses) | 0.473 | 0.750 | 16 |

MRR: 1 means the hidden partner was ranked first every time. Read the trained row against TF-IDF: if it is not higher, the encoder is not yet earning its place on this corpus, and `ask` still works from TF-IDF alone.

## Suggested relations (0)

A pair is suggested only if the model puts it at least as close as the weakest relation your corpus already holds (similarity 0.56).

- None. No pair your notes leave unrelated comes that close.

Closest unrelated pairs, for interest only (not suggested unless listed above):

- 0.34: Condition 11 ~ Transitions
- 0.25: Limexvarion, Limnion, Liminvarion ~ Whole Self
- 0.22: Dialexion ~ Ground
- 0.22: EGE ~ UMIPS
- 0.21: Conservation ~ Ground
