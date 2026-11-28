import pytest

from video2d.characters import CharacterDefinition, CharacterRig


def _rig(nodes):
    return CharacterRig(CharacterDefinition.from_dict({
        "character_format_version": "1.0.0",
        "id": "uji-transformasi-pivot",
        "root_node": "root",
        "nodes": nodes,
    }))


@pytest.mark.parametrize("angle", [0, 90, 180])
def test_pivot_local_selalu_dipetakan_ke_posisi_parent(angle):
    pivot = (13.0, 7.0)
    target = (120.0, 85.0)
    node = _rig([{
        "id": "root", "x": target[0], "y": target[1],
        "pivot": {"x": pivot[0], "y": pivot[1]},
        "rotation_deg": angle,
    }]).evaluate()[0]
    a, b, c, d, tx, ty = node.world_matrix
    aktual = (a * pivot[0] + c * pivot[1] + tx,
              b * pivot[0] + d * pivot[1] + ty)
    assert aktual == pytest.approx(target, abs=1e-9)


@pytest.mark.parametrize(
    ("sx", "sy", "angle"),
    [(2.0, 2.0, 0), (2.0, 2.0, 90), (2.0, 3.0, 0), (2.0, 3.0, 90)],
)
def test_skala_seragam_dan_non_uniform_tetap_berporos_pada_pivot(sx, sy, angle):
    pivot = (8.0, 11.0)
    target = (30.0, 45.0)
    node = _rig([{
        "id": "root", "x": target[0], "y": target[1],
        "pivot": {"x": pivot[0], "y": pivot[1]},
        "rotation_deg": angle, "scale_x": sx, "scale_y": sy,
    }]).evaluate()[0]
    a, b, c, d, tx, ty = node.world_matrix
    assert (a * pivot[0] + c * pivot[1] + tx,
            b * pivot[0] + d * pivot[1] + ty) == pytest.approx(target, abs=1e-9)


def test_transformasi_parent_child_mengomposisikan_pivot_dengan_benar():
    result = {node.id: node for node in _rig([
        {"id": "root", "x": 100, "y": 50, "rotation_deg": 90},
        {"id": "child", "parent": "root", "x": 10, "y": 0,
         "pivot": {"x": 4, "y": 2}, "rotation_deg": 180},
    ]).evaluate()}
    # Pivot lokal child (4,2) dipetakan ke (10,0) di ruang parent,
    # lalu posisi itu diputar oleh parent 90 derajat dan ditranslasikan.
    a, b, c, d, tx, ty = result["child"].world_matrix
    assert (a * 4 + c * 2 + tx, b * 4 + d * 2 + ty) == pytest.approx(
        (100, 60), abs=1e-9
    )
