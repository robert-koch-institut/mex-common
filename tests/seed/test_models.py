from collections.abc import Sequence
from types import NoneType, UnionType
from typing import Any, Union, get_args, get_origin

import pytest

from mex.common.fields import REFERENCE_FIELDS_BY_CLASS_NAME
from mex.common.models import (
    AnyExtractedModel,
    BaseModel,
    ExtractedContactPoint,
    ExtractedOrganizationalUnit,
    ExtractedPerson,
    ExtractedPrimarySource,
)
from mex.common.seed.models import (
    SeedContactPoint,
    SeedOrganizationalUnit,
    SeedPerson,
    SeedPrimarySource,
)

SEED_AND_EXTRACTED_MODEL_CLASSES: list[
    tuple[type[BaseModel], type[AnyExtractedModel]]
] = [
    (SeedContactPoint, ExtractedContactPoint),
    (SeedOrganizationalUnit, ExtractedOrganizationalUnit),
    (SeedPerson, ExtractedPerson),
    (SeedPrimarySource, ExtractedPrimarySource),
]
EXCLUDED_EXTRACTED_FIELDS = {
    "entityType",
    "hadPrimarySource",
    "identifierInPrimarySource",
    "stableTargetId",
    "supersededBy",
}


def _reference_fields(extracted_model: type[AnyExtractedModel]) -> set[str]:
    return set(REFERENCE_FIELDS_BY_CLASS_NAME[extracted_model.__name__]) - {
        "hadPrimarySource"
    }


def _expected_reference_annotation(annotation: Any) -> Any:  # noqa: ANN401
    """Swap merged identifiers in a reference annotation for plain strings."""
    origin = get_origin(annotation)
    if origin is Sequence:
        return Sequence[str]
    if origin in (Union, UnionType) and NoneType in get_args(annotation):
        return str | None
    return str


@pytest.fixture(
    params=SEED_AND_EXTRACTED_MODEL_CLASSES,
    ids=lambda pair: pair[0].__name__,
)
def model_pair(
    request: pytest.FixtureRequest,
) -> tuple[type[BaseModel], type[AnyExtractedModel]]:
    pair: tuple[type[BaseModel], type[AnyExtractedModel]] = request.param
    return pair


def test_seed_model_field_names(
    model_pair: tuple[type[BaseModel], type[AnyExtractedModel]],
) -> None:
    seed_model, extracted_model = model_pair
    expected = set(extracted_model.model_fields) - EXCLUDED_EXTRACTED_FIELDS
    assert set(seed_model.model_fields) == expected | {"identifier"}


def test_seed_model_identifier(
    model_pair: tuple[type[BaseModel], type[AnyExtractedModel]],
) -> None:
    seed_model, _ = model_pair
    info = seed_model.model_fields["identifier"]
    assert info.annotation is str
    assert info.is_required()


def test_seed_model_has_no_excluded_attributes(
    model_pair: tuple[type[BaseModel], type[AnyExtractedModel]],
) -> None:
    seed_model, _ = model_pair
    for name in [*EXCLUDED_EXTRACTED_FIELDS, "stemType"]:
        assert not hasattr(seed_model, name), name


def test_seed_model_required_fields(
    model_pair: tuple[type[BaseModel], type[AnyExtractedModel]],
) -> None:
    seed_model, extracted_model = model_pair
    shared = set(seed_model.model_fields) - {"identifier"}
    assert {name: seed_model.model_fields[name].is_required() for name in shared} == {
        name: extracted_model.model_fields[name].is_required() for name in shared
    }


def test_seed_model_field_constraints(
    model_pair: tuple[type[BaseModel], type[AnyExtractedModel]],
) -> None:
    seed_model, extracted_model = model_pair
    shared = set(seed_model.model_fields) - {"identifier"}
    assert {name: seed_model.model_fields[name].metadata for name in shared} == {
        name: extracted_model.model_fields[name].metadata for name in shared
    }


def test_seed_model_annotations(
    model_pair: tuple[type[BaseModel], type[AnyExtractedModel]],
) -> None:
    seed_model, extracted_model = model_pair
    reference_fields = _reference_fields(extracted_model)
    shared = set(seed_model.model_fields) - {"identifier"}
    assert {name: seed_model.model_fields[name].annotation for name in shared} == {
        name: (
            _expected_reference_annotation(info.annotation)
            if name in reference_fields
            else info.annotation
        )
        for name, info in extracted_model.model_fields.items()
        if name in shared
    }
