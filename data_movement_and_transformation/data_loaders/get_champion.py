import pandas as pd
from utils.progress import report

from mage_ai.pipeline_services.models import feature_service, model_metadata
if 'data_loader' not in globals():
    from mage_ai.data_preparation.decorators import data_loader
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


@data_loader
def find_champion(*args, **kwargs):
    """
    Asks MLflow which version of our model is in use.

    The model knows which list of features it studied, so we don't write it again in this pipeline.
    If one day we train with weekly_sales_v2, the champion continues with v1 until the new model
    wins, and nobody has to remember to change a variable that day.

    Returns:
        pd.DataFrame: one row, with the version, its features and its error in the exam.
    """
    name = kwargs["MODEL_NAME"]
    uri = f"models:/{name}@champion"
    model = model_metadata(name, uri)
    champion = pd.DataFrame([{
        "model": name,
        "version": int(model["version"]),
        "run_id": model["run_id"],
        "feature_service": feature_service(name, uri),
        "wape": model["metrics"]["wape"],
    }])
    report(
        f"Version {champion['version'][0]} of {name}. In its exam it missed "
        f"{champion['wape'][0]:.1f} of each 100 bottles.",
        **kwargs,
    )
    return champion


@test
def test_knows_its_features(champion, *args) -> None:
    """
    Without the name of the feature service we don't know what to ask the feature store.
    """
    assert champion["feature_service"].notna().all(), "The model has no feast.feature_service tag"
