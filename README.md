# gwflow-hmftools-cuppa

Predict tumor type from paired PURPLE and LINX DNA features using CUPPA 2.5.1. For research use only.

Use only a trusted GRCh38 CUPPA classifier. Pickles can execute code. The simulated model is for testing only. RNA and virus interpretation are excluded.

## Example

Run [the example](example/workflow.py) from its directory with Python 3.12,
gwflow 1.2.1 or later in the 1.x series, and Apptainer on x86-64 Linux.
Use an absolute `WORKFLOW_SIF` path for source builds. Released packages
default to the verified registry image. Start local workers in the same directory
with `gwflow -b local workers -n 2 --max-memory 4g`.

```bash
gwflow -b local run
gwflow -b local wait
ls results/cuppa
```

The retained keys are `features`, `predictions`, `vis_data`, `plot`.
Set cores, memory, and walltime in [the job profile](example/profile.toml).
See [the release guide](docs/releasing.md) for installed tests and publication.

## Rebuild the example classifier

The example uses invented associations to exercise prediction and plotting.
Its probabilities have no scientific meaning. Run the following in the locked
runtime using [HMF mock training tables](https://github.com/hartwigmedical/hmftools/tree/fea25c613fa509763dd358bd73c7c27f66e15caf/cuppa/src/main/python/pycuppa/resources/mock_data/training_data).

```bash
python example/train_fixture.py /path/to/training_data test-classifier.pickle.gz
```

The example classifier SHA-256 is
`ddfa836ac266c03e2e134f9f91b6f3d243a60c6626052ab4101c9ce0022dabfe`.
A fresh export may differ because the serialized metadata can change.

Pass the VirusInterpreter annotated TSV as `virus_annotation` to include viral findings.
