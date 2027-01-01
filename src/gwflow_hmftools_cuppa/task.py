import json
import shlex
from collections.abc import Mapping
from importlib.resources import files
from pathlib import Path

from gwflow import Task, task_template

from .inputs import required, stage_inputs
from .parameters import validate_sample
from .resources import job_budget


def _image(path):
    if path is not None:
        path = Path(path)
        if not path.is_absolute() or not path.name:
            raise ValueError("image must be an absolute path to a staged SIF")
        return path
    manifest = json.loads(files(__package__).joinpath("image-manifest.json").read_text())
    if not manifest:
        raise ValueError("This build has no published image. Pass image= with an absolute SIF path.")
    return manifest["runtime"]["registry_ref"]


@task_template
def cuppa(
    *,
    tumor: str,
    purple: Mapping,
    linx: Mapping,
    classifier,
    resources: Mapping,
    virus_annotation=None,
    image: str | Path | None = None,
) -> Task:
    """Predict tumor type from paired PURPLE and LINX DNA features."""
    validate_sample(tumor)
    options, heap = job_budget(resources)
    staged = stage_inputs(tumor, purple, linx, classifier)
    virus_args = []
    if virus_annotation is not None:
        staged[f"virus/{tumor}.virus.annotated.tsv"] = required("virus_annotation", virus_annotation)
        virus_args = ["-virus_dir", "virus/"]
    outputs = {
        "features": f"{tumor}.cuppa_data.tsv.gz",
        "predictions": f"{tumor}.cuppa.pred_summ.tsv",
        "vis_data": f"{tumor}.cuppa.vis_data.tsv",
        "plot": f"{tumor}.cuppa.vis.png",
    }
    task = Task(inputs=list(staged.values()))
    target = task.target("process", inputs=task.inputs, stage_as=staged,
                         outputs=list(outputs.values()), image=_image(image), **options)
    run = ["micromamba", "run", "-p", "/opt/conda/envs/runtime"]
    prep = shlex.join([
        *run, "cuppa", f"-Xmx{heap}m", "com.hartwig.hmftools.cup.prep.CuppaDataPrep",
        "-sample", tumor, "-categories", "DNA", "-ref_genome_version", "38",
        "-purple_dir", "purple/", "-linx_dir", "linx/", *virus_args, "-output_dir", "./",
    ])
    predict = shlex.join([
        *run, "python", "-I", "-m", "cuppa.predict", "--sample_id", tumor,
        "--features_path", outputs["features"], "--clf_group", "DNA",
        "--classifier_path", "classifier.pickle.gz", "--output_dir", "./",
    ])
    target << f"{prep} && {predict}"
    for key, name in outputs.items():
        task.retain(key, source=target.output(name), path=name)
    return task
