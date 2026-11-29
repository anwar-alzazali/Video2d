from PIL import Image
import pytest

from video2d.assets import AssetRegistry
from video2d.effects import (
    EffectsDefinition, EffectsError, EffectsInstance, validate_effects,
)


def _registry(tmp_path):
    Image.new("RGBA", (8, 8), (255, 255, 255, 255)).save(tmp_path / "mask.png")
    return AssetRegistry.from_project({"assets": [
        {"id": "mask", "type": "raster", "source": "mask.png"},
    ]}, tmp_path)


def test_effects_definition_can_combine_shadow_and_mask():
    definition = EffectsDefinition.from_dict({
        "id": "efek",
        "shadow": {
            "offset_x": 3, "offset_y": 4, "blur_radius": 2,
            "color": "#202020", "opacity": 0.4,
        },
        "mask": {"asset": "mask", "mode": "inverse_alpha"},
    })
    assert definition.shadow.offset_x == 3
    assert definition.shadow.blur_radius == 2
    assert definition.mask.asset_id == "mask"
    assert definition.mask.mode == "inverse_alpha"


@pytest.mark.parametrize("values", [
    {"opacity": -0.1},
    {"opacity": 1.1},
    {"blur_radius": -1},
    {"offset_x": float("nan")},
])
def test_shadow_rejects_invalid_parameters(values):
    with pytest.raises(EffectsError):
        EffectsDefinition.from_dict({"id": "bayang", "shadow": values})


@pytest.mark.parametrize("mode", ["alpha", "inverse_alpha"])
def test_mask_accepts_explicit_modes(mode):
    definition = EffectsDefinition.from_dict({
        "id": "mask", "mask": {"asset": "mask", "mode": mode},
    })
    assert definition.mask.mode == mode


def test_mask_rejects_unsupported_mode():
    with pytest.raises(EffectsError, match="Mode mask"):
        EffectsDefinition.from_dict({
            "id": "mask", "mask": {"asset": "mask", "mode": "multiply"},
        })


def test_effect_instance_must_match_definition_and_registered_mask(tmp_path):
    registry = _registry(tmp_path)
    definition = EffectsDefinition.from_dict({
        "id": "efek", "mask": {"asset": "mask"},
    })
    instance = EffectsInstance.from_dict({
        "id": "terapan", "effects": "efek", "target": "tokoh",
    })
    validate_effects(definition, instance, registry)
    wrong = EffectsInstance.from_dict({
        "id": "terapan", "effects": "lain", "target": "tokoh",
    })
    with pytest.raises(EffectsError, match="menunjuk"):
        validate_effects(definition, wrong, registry)


def test_effects_reject_missing_mask_asset(tmp_path):
    registry = AssetRegistry.from_project({"assets": []}, tmp_path)
    definition = EffectsDefinition.from_dict({
        "id": "efek", "mask": {"asset": "hilang"},
    })
    instance = EffectsInstance.from_dict({
        "id": "terapan", "effects": "efek", "target": "tokoh",
    })
    with pytest.raises(EffectsError, match="tidak terdaftar"):
        validate_effects(definition, instance, registry)


def test_shadow_rejects_invalid_color():
    with pytest.raises(EffectsError, match="HEX"):
        EffectsDefinition.from_dict({
            "id": "bayang", "shadow": {"color": "not-a-color"},
        })


def test_mask_rejects_non_text_mode():
    with pytest.raises(EffectsError, match="Mode mask"):
        EffectsDefinition.from_dict({
            "id": "mask", "mask": {"asset": "mask", "mode": []},
        })
