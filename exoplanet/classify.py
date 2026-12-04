from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split

from config import KOI_COLUMNS

FEATURE_COLUMNS = [c for c in KOI_COLUMNS if c not in ("kepid", "kepoi_name", "koi_disposition", "koi_score")]


def prepare_features(koi_table):
    working = koi_table.dropna(subset=FEATURE_COLUMNS + ["koi_disposition"]).copy()
    features = working[FEATURE_COLUMNS]
    labels = working["koi_disposition"]
    return features, labels, working


def train_classifier(features, labels):
    x_train, x_test, y_train, y_test = train_test_split(
        features, labels, test_size=0.25, random_state=42, stratify=labels
    )

    model = RandomForestClassifier(n_estimators=300, random_state=42, class_weight="balanced")
    model.fit(x_train, y_train)
    predictions = model.predict(x_test)

    metrics = {
        "accuracy": accuracy_score(y_test, predictions),
        "report": classification_report(y_test, predictions, output_dict=True),
        "confusion_matrix": confusion_matrix(y_test, predictions, labels=model.classes_),
        "classes": list(model.classes_),
        "feature_importances": dict(zip(FEATURE_COLUMNS, model.feature_importances_)),
    }
    return model, metrics
