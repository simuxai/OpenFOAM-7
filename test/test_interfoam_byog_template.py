"""Static contract for the OpenFOAM-7 interFoam BYOG tutorial template."""
from pathlib import Path
import re


ROOT = (
    Path(__file__).resolve().parents[1]
    / "tutorials/multiphase/interFoam/RAS/BYOG"
)
FIELDS = {"alpha.water", "U", "p_rgh", "k", "omega", "nut"}


def _entries(path: Path) -> set[str]:
    text = path.read_text()
    return set(re.findall(r"^    (\w+)\n    \{", text, re.MULTILINE))


def test_required_case_files_and_adaptive_controls():
    for field in FIELDS:
        assert (ROOT / "0" / f"{field}.orig").is_file()
    for relative in (
        "constant/g",
        "constant/hRef",
        "constant/transportProperties",
        "constant/turbulenceProperties",
        "system/blockMeshDict",
        "system/controlDict",
        "system/decomposeParDict",
        "system/fvSchemes",
        "system/fvSolution",
        "system/setFieldsDict",
    ):
        assert (ROOT / relative).is_file(), relative

    control = (ROOT / "system/controlDict").read_text()
    assert "application     interFoam;" in control
    assert "adjustTimeStep  yes;" in control
    assert "maxCo           1;" in control
    assert "maxAlphaCo      1;" in control
    assert "maxDeltaT       0.01;" in control
    assert "functions" not in control


def test_template_is_self_contained_and_transient():
    text = "\n".join(
        path.read_text() for path in ROOT.rglob("*") if path.is_file()
    )
    assert "#calc" not in text
    assert "codedFixedValue" not in text
    assert "localEuler" not in text
    assert "default         Euler;" in (
        ROOT / "system/fvSchemes"
    ).read_text()
    assert not list(ROOT.rglob("topoSetDict.*"))
    assert not (ROOT / "system/snappyHexMeshDict").exists()


def test_patch_coverage_and_water_initialization():
    mesh_patches = _entries(ROOT / "system/blockMeshDict")
    assert mesh_patches == {
        "inlet", "outlet", "atmosphere", "sides", "hull"
    }
    for field in FIELDS:
        patches = _entries(ROOT / "0" / f"{field}.orig")
        assert patches == mesh_patches, (field, patches)

    h_ref = (ROOT / "constant/hRef").read_text()
    set_fields = (ROOT / "system/setFieldsDict").read_text()
    assert "value           0.244;" in h_ref
    assert "(999 999 0.244)" in set_fields
    assert "volScalarFieldValue alpha.water 0" in set_fields
    assert "volScalarFieldValue alpha.water 1" in set_fields


if __name__ == "__main__":
    test_required_case_files_and_adaptive_controls()
    test_template_is_self_contained_and_transient()
    test_patch_coverage_and_water_initialization()
    print("interFoam BYOG static checks passed")
