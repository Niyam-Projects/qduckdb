import re

from qgis.core import QgsProviderRegistry, QgsRectangle

from qduckdb.provider.duckdb_provider import DuckdbProvider
from qduckdb.provider.duckdb_provider_metadata import DuckdbProviderMetadata


def register_provider_if_necessary():
    """Load duckdb provider if it has not already been loaded"""
    registry = QgsProviderRegistry.instance()
    if "duckdb" in registry.providerList():
        # provider has already been loaded, exit
        return

    # load the provider
    duckdb_metadata = DuckdbProviderMetadata()
    assert registry.registerProvider(duckdb_metadata)
    assert registry.providerMetadata(DuckdbProvider.providerKey()) == duckdb_metadata


def compare_rectangles(
    rect_a: QgsRectangle, rect_b: QgsRectangle, tol: float = 0.00001
) -> bool:
    """
    Check that two rectangle coordinates are equal
    within a specified tolerance
    """
    coords_funcs = [
        QgsRectangle.xMinimum,
        QgsRectangle.xMaximum,
        QgsRectangle.yMinimum,
        QgsRectangle.yMaximum,
    ]
    for coord_func in coords_funcs:
        if abs(float(coord_func(rect_a)) - float(coord_func(rect_b))) > tol:
            return False

    return True


def compareWkt(a, b, tol=0.000001):
    """
    Compares two WKT strings, ignoring allowed differences between strings
    and allowing a tolerance for coordinates
    """
    # ignore case
    a0 = a.lower()
    b0 = b.lower()

    # remove optional spaces before z/m
    r = re.compile(r"\s+([zm])")
    a0 = r.sub(r"\1", a0)
    b0 = r.sub(r"\1", b0)

    # spaces before brackets are optional
    r = re.compile(r"\s*\(\s*")
    a0 = r.sub("(", a0)
    b0 = r.sub("(", b0)
    # spaces after brackets are optional
    r = re.compile(r"\s*\)\s*")
    a0 = r.sub(")", a0)
    b0 = r.sub(")", b0)

    # compare the structure
    r0 = re.compile(r"-?\d+(?:\.\d+)?(?:[eE]\d+)?")
    r1 = re.compile(r"\s*,\s*")
    a0 = r1.sub(",", r0.sub("#", a0))
    b0 = r1.sub(",", r0.sub("#", b0))
    if a0 != b0:
        return False

    # compare the numbers with given tolerance
    a0 = r0.findall(a)
    b0 = r0.findall(b)
    if len(a0) != len(b0):
        return False

    for a1, b1 in zip(a0, b0):
        if not doubleNear(a1, b1, tol):
            return False

    return True
