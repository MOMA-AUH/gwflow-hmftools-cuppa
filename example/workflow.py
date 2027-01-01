import os
import tomllib
from pathlib import Path

from gwflow import Workflow
from gwflow_hmftools_cuppa import cuppa


profile = tomllib.loads(Path(__file__).with_name("profile.toml").read_text())
gwf = Workflow()
analysis = gwf.task(
    cuppa(
        tumor="tumour",
        purple={
            "somatic_vcf": "data/purple/tumour.purple.somatic.vcf.gz",
            "somatic_sv_vcf": "data/purple/tumour.purple.sv.vcf.gz",
            "purity": "data/purple/tumour.purple.purity.tsv",
            "somatic_drivers": "data/purple/tumour.purple.driver.catalog.somatic.tsv",
            "purple_qc": "data/purple/tumour.purple.qc",
        },
        linx={
            "clusters": "data/linx/tumour.linx.clusters.tsv",
            "driver_catalog": "data/linx/tumour.linx.driver.catalog.tsv",
            "fusions": "data/linx/tumour.linx.fusion.tsv",
        },
        classifier="data/classifier.pickle.gz",
        virus_annotation="data/tumour.virus.annotated.tsv",
        resources=profile["resources"],
        image=os.environ.get("WORKFLOW_SIF"),
    ),
    key="pair",
    result_dir="cuppa",
)
