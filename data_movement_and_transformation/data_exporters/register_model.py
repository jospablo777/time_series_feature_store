import logging
import warnings

from utils import DATA
from utils.forecaster import PARAMETERS, TREES, train_model
from utils.progress import report

import mlflow
import pandas as pd
from mage_ai.feature_stores import parity
if 'data_exporter' not in globals():
    from mage_ai.data_preparation.decorators import data_exporter
if 'test' not in globals():
    from mage_ai.data_preparation.decorators import test


# MLflow tells us each step it takes. We only want to hear about problems
logging.getLogger("mlflow").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", module="mlflow")


@data_exporter
def register(data, errors, *args, **kwargs):
    """
    Trains the model that we will use, and stores it with everything we need to know about it.

    The exam told us how good our recipe is. The model that took it didn't study the last year, and
    the last year is the one that looks more like tomorrow. So now we follow the same recipe with
    all the rows, and this is the model that goes to work.

    MLflow gives it a version number. When the run ends, MageML reads releases/weekly_sales.yaml and
    decides if this version takes the place of the one in use.

    Args:
        data (pd.DataFrame): all the questions, with their features and answers.
        errors (pd.DataFrame): the results of the exam.

    Returns:
        pd.DataFrame: one row, with the version and its results.
    """
    name = kwargs["MODEL_NAME"]
    report(f"Training with {len(data):,} rows.", **kwargs)
    model = train_model(data)

    exam = errors.loc[errors["horizon"] == 0].iloc[0]
    metrics = {
        "wape": exam["model"],
        "wape_first_guess": exam["first_guess"],
        "wape_last_week": exam["last_week"],
        # From 0 to 100: how much of the error of our first guess disappears with the model
        "improvement": 100 * (1 - exam["model"] / exam["first_guess"]),
        "exam_rows": int((data["split"] == "test").sum()),
    }

    # The features are part of the model. If somebody changes how we calculate one of them, the
    # model keeps working and its forecasts are wrong. MageML can write down how they are today
    # (their types, their sources, their code), and before each prediction we compare.
    features = parity.signature(parity.registry(kwargs["repo_path"]), kwargs["FEATURE_SERVICE"])

    if mlflow.get_experiment_by_name(name) is None:
        mlflow.create_experiment(name, artifact_location=(DATA / "mlflow").as_uri())
    mlflow.set_experiment(name)
    with mlflow.start_run(run_name=f"sales until {data['week'].max()}"):
        mlflow.log_params({
            **PARAMETERS,
            "trees": TREES,
            "rows": len(data),
            "first_question": str(data["event_timestamp"].min().date()),
            "last_question": str(data["event_timestamp"].max().date()),
        })
        # The prediction pipeline reads this tag to know which features it has to ask for
        mlflow.set_tag("feast.feature_service", kwargs["FEATURE_SERVICE"])
        mlflow.log_metrics(metrics)
        mlflow.log_dict(features, "features.json")
        logged = mlflow.lightgbm.log_model(model, name="model", registered_model_name=name)

    report(f"Version {logged.registered_model_version} of {name} is in the registry.", **kwargs)
    return pd.DataFrame([{"model": name, "version": logged.registered_model_version, **metrics}])


@test
def test_there_is_a_version(output, *args) -> None:
    """
    Without a version in the registry, the prediction pipeline continues with the old model.
    """
    assert output["version"].notna().all(), "MLflow didn't register the model"
