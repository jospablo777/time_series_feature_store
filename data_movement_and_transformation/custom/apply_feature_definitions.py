import logging
import subprocess
import sys
from pathlib import Path

import pandas as pd
from feast import FeatureStore
from utils.progress import report
if 'custom' not in globals():
    from mage_ai.data_preparation.decorators import custom
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


# Feast tells us each time it opens the registry. We only want to hear about problems
logging.getLogger("feast").setLevel(logging.WARNING)


@custom
def apply_definitions(*args, **kwargs):
    """
    Updates the catalog of our feature store with what we wrote in the folder feature_store.

    It runs the same command you would type in the terminal, inside that folder:

        uv run feast apply

    Feast reads our Python files and writes in the registry which features exist. We do it in each
    run, so the catalog always tells the truth about the data that comes next.

    This block and the next one run in our Feast worker, a separate environment. Feast needs
    pandas 2, and the rest of our project already works with pandas 3.

    Returns:
        pd.DataFrame: the catalog, with one row per feature.
    """
    repo = Path(kwargs["FEATURE_REPO"]).resolve()
    feast = Path(sys.executable).with_name("feast")
    result = subprocess.run([feast, "apply"], cwd=repo, capture_output=True, text=True)
    # Feast explains what is wrong in the definitions, so we show its words
    assert result.returncode == 0, result.stderr

    store = FeatureStore(repo_path=repo)
    views = store.list_feature_views() + store.list_on_demand_feature_views()
    catalog = pd.DataFrame([
        {
            "feature_view": view.name,
            "feature": feature.name,
            "type": str(feature.dtype),
            "description": feature.description,
        }
        for view in views
        for feature in view.features
    ])
    report(f"The catalog has {len(catalog)} features in {len(views)} feature views.", **kwargs)
    return catalog


@test
def test_everything_has_a_description(catalog, *args) -> None:
    """
    Nobody reuses a feature they don't understand.
    """
    nameless = catalog.loc[catalog["description"].fillna("") == "", "feature"].tolist()
    assert not nameless, f"These features have no description: {nameless}"


@test
def test_we_are_in_the_worker(catalog, *args) -> None:
    """
    Feast doesn't support pandas 3 yet. If we see it here, the worker is taking the packages of
    another environment.
    """
    assert pd.__version__.startswith("2."), f"The Feast worker found pandas {pd.__version__}"
