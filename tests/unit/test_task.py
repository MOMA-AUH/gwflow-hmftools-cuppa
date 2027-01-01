import runpy
import unittest
from pathlib import Path
from unittest.mock import patch

from gwflow_hmftools_cuppa import cuppa


class TaskTests(unittest.TestCase):
    def test_example(self):
        with patch.dict("os.environ", WORKFLOW_SIF="/fixture.sif"):
            workflow = runpy.run_path(Path(__file__).resolve().parents[2] / "example/workflow.py")
        self.assertEqual(set(workflow["analysis"].outputs), {'predictions', 'plot', 'vis_data', 'features'})

    def test_viral_feature_input(self):
        from gwflow import Workflow
        with patch.dict("os.environ", WORKFLOW_SIF="/fixture.sif"), patch.object(
                Workflow, "task", autospec=True, side_effect=Workflow.task) as register:
            runpy.run_path(Path(__file__).resolve().parents[2] / "example/workflow.py")
        target = register.call_args.args[1].targets["process"]
        self.assertIn("-virus_dir virus/", target.spec)
        self.assertEqual(target.stage_as["virus/tumour.virus.annotated.tsv"], "data/tumour.virus.annotated.tsv")

    def test_inputs(self):
        args = dict(tumor="tumour", resources=dict(cores=1, memory="3g", walltime="00:05:00"),
                    image="/fixture.sif", purple={})
        with self.assertRaisesRegex(ValueError, "somatic_vcf"):
            cuppa(**args, linx={}, classifier="model")
        with self.assertRaisesRegex(ValueError, "tumor"):
            cuppa(**(args | dict(tumor="../T")), linx={}, classifier="model")
