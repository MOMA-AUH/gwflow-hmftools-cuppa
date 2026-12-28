from collections.abc import Mapping


def required(name, value):
    if value is None or (isinstance(value, str) and not value.strip()):
        raise ValueError(f"Missing input {name}")
    return value


def stage_inputs(tumor, purple, linx, classifier):
    if not isinstance(purple, Mapping):
        raise TypeError("purple must be a mapping")
    if not isinstance(linx, Mapping):
        raise TypeError("linx must be a mapping")
    return {
        f"purple/{tumor}.purple.somatic.vcf.gz": required("purple.somatic_vcf", purple.get("somatic_vcf")),
        f"purple/{tumor}.purple.sv.vcf.gz": required("purple.somatic_sv_vcf", purple.get("somatic_sv_vcf")),
        f"purple/{tumor}.purple.purity.tsv": required("purple.purity", purple.get("purity")),
        f"purple/{tumor}.purple.driver.catalog.somatic.tsv": required("purple.somatic_drivers", purple.get("somatic_drivers")),
        f"purple/{tumor}.purple.qc": required("purple.purple_qc", purple.get("purple_qc")),
        f"linx/{tumor}.linx.clusters.tsv": required("linx.clusters", linx.get("clusters")),
        f"linx/{tumor}.linx.driver.catalog.tsv": required("linx.driver_catalog", linx.get("driver_catalog")),
        f"linx/{tumor}.linx.fusion.tsv": required("linx.fusions", linx.get("fusions")),
        "classifier.pickle.gz": required("classifier", classifier),
    }
