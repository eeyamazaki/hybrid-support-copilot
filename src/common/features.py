import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, TransformerMixin
from sklearn.preprocessing import LabelEncoder


STAT_COLUMNS = [
    "char_length",
    "word_count",
    "avg_word_length",
    "uppercase_ratio",
    "digit_ratio",
]


def extract_text_features(texts) -> pd.DataFrame:
    """Calcula descritores numéricos interpretáveis para modelagem e monitoramento de drift."""
    records = []
    for raw in texts:
        text = "" if raw is None or (isinstance(raw, float) and np.isnan(raw)) else str(raw)
        char_len = len(text)
        words = text.split()
        word_count = len(words)
        avg_word_len = float(np.mean([len(w) for w in words])) if words else 0.0
        upper_count = sum(1 for c in text if c.isupper())
        digit_count = sum(1 for c in text if c.isdigit())
        denom = max(char_len, 1)
        records.append(
            {
                "char_length": char_len,
                "word_count": word_count,
                "avg_word_length": avg_word_len,
                "uppercase_ratio": upper_count / denom,
                "digit_ratio": digit_count / denom,
            }
        )
    return pd.DataFrame(records, columns=STAT_COLUMNS)


class TextStatsExtractor(BaseEstimator, TransformerMixin):
    """Transformer compatível com scikit-learn para extração de estatísticas textuais."""

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        if isinstance(X, pd.DataFrame):
            series = X.iloc[:, 0]
        elif isinstance(X, pd.Series):
            series = X
        else:
            series = pd.Series(list(X))
        df_stats = extract_text_features(series)
        return df_stats.to_numpy(dtype=np.float64)


class StringTargetWrapper(BaseEstimator, ClassifierMixin):
    """Encapsula classificadores que exigem alvos numéricos (ex.: XGBoost) expondo classes em texto."""

    def __init__(self, estimator):
        self.estimator = estimator

    def fit(self, X, y):
        self._encoder = LabelEncoder()
        y_enc = self._encoder.fit_transform(y)
        self.classes_ = self._encoder.classes_
        self.estimator.fit(X, y_enc)
        return self

    def predict(self, X):
        preds = self.estimator.predict(X)
        return self._encoder.inverse_transform(preds)

    def predict_proba(self, X):
        return self.estimator.predict_proba(X)
