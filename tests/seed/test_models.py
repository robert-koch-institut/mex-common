from collections.abc import Sequence
from types import NoneType, UnionType
from typing import Any, Union, get_args, get_origin

import pytest
from pydantic import ValidationError
from pydantic.fields import FieldInfo

from mex.common.models import (
    AnyBaseModel,
    BaseContactPoint,
    BaseModel,
    BaseOrganizationalUnit,
    BasePerson,
    BasePrimarySource,
)
from mex.common.seed.models import (
    SeedContactPoint,
    SeedIdentifier,
    SeedOrganizationalUnit,
    SeedPerson,
    SeedPrimarySource,
)
from mex.common.types import MERGED_IDENTIFIER_CLASSES
from mex.common.utils import contains_only_types, get_all_fields

ModelPair = tuple[type[BaseModel], type[AnyBaseModel]]

SEED_AND_BASE_MODEL_CLASSES: list[ModelPair] = [
    (SeedContactPoint, BaseContactPoint),
    (SeedOrganizationalUnit, BaseOrganizationalUnit),
    (SeedPerson, BasePerson),
    (SeedPrimarySource, BasePrimarySource),
]


def _reference_fields(base_model: type[AnyBaseModel]) -> set[str]:
    return {
        name
        for name, info in get_all_fields(base_model).items()
        if contains_only_types(info, *MERGED_IDENTIFIER_CLASSES)
    }


def _expected_reference_annotation(annotation: Any) -> Any:  # noqa: ANN401
    """Swap merged identifiers in a reference annotation for seed identifiers."""
    origin = get_origin(annotation)
    if origin is Sequence:
        return Sequence[SeedIdentifier]
    if origin in (Union, UnionType) and NoneType in get_args(annotation):
        return SeedIdentifier | None
    return SeedIdentifier


@pytest.fixture(params=SEED_AND_BASE_MODEL_CLASSES, ids=lambda pair: pair[0].__name__)
def model_pair(request: pytest.FixtureRequest) -> ModelPair:
    pair: ModelPair = request.param
    return pair


def test_seed_model_field_names(model_pair: ModelPair) -> None:
    seed_model, base_model = model_pair
    assert set(seed_model.model_fields) == {*base_model.model_fields, "identifier"}


def test_seed_model_identifier(model_pair: ModelPair) -> None:
    seed_model, _ = model_pair
    info = seed_model.model_fields["identifier"]
    expected = FieldInfo.from_annotation(SeedIdentifier)
    assert info.annotation is expected.annotation is str
    assert info.metadata == expected.metadata
    assert info.is_required()


def test_seed_model_has_no_excluded_attributes(model_pair: ModelPair) -> None:
    seed_model, _ = model_pair
    for name in [
        "entityType",
        "hadPrimarySource",
        "identifierInPrimarySource",
        "stableTargetId",
        "stemType",
        "supersededBy",
    ]:
        assert not hasattr(seed_model, name), name


def test_seed_model_required_fields(model_pair: ModelPair) -> None:
    seed_model, base_model = model_pair
    assert {
        name: info.is_required() for name, info in base_model.model_fields.items()
    } == {
        name: seed_model.model_fields[name].is_required()
        for name in base_model.model_fields
    }


def test_seed_model_field_constraints(model_pair: ModelPair) -> None:
    seed_model, base_model = model_pair
    assert {name: info.metadata for name, info in base_model.model_fields.items()} == {
        name: seed_model.model_fields[name].metadata for name in base_model.model_fields
    }


def test_seed_model_annotations(model_pair: ModelPair) -> None:
    seed_model, base_model = model_pair
    reference_fields = _reference_fields(base_model)
    assert {
        name: (
            _expected_reference_annotation(info.annotation)
            if name in reference_fields
            else info.annotation
        )
        for name, info in base_model.model_fields.items()
    } == {
        name: seed_model.model_fields[name].annotation
        for name in base_model.model_fields
    }


@pytest.mark.parametrize(
    "value",
    ["", "a\nb", "a\rb", "x" * 1001],
    ids=["empty", "newline", "carriage-return", "too-long"],
)
@pytest.mark.parametrize(
    "field",
    ["identifier", "parentUnit", "unitOf"],
    ids=["identifier", "optional-reference", "list-reference"],
)
def test_seed_identifier_rejects_invalid_values(field: str, value: str) -> None:
    data = {"identifier": "unit", "name": [{"value": "Unit"}]}
    with pytest.raises(ValidationError):
        SeedOrganizationalUnit.model_validate(
            {**data, field: [value] if field == "unitOf" else value}
        )


def test_seed_identifier_accepts_valid_values() -> None:
    unit = SeedOrganizationalUnit.model_validate(
        {
            "identifier": "child-unit",
            "name": [{"value": "Unit"}],
            "parentUnit": "parent-unit",
            "unitOf": ["x" * 1000],
        }
    )
    assert unit.identifier == "child-unit"
