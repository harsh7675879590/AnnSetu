"""Runtime AI inference for dynamic pricing and seller demand forecasting."""

from datetime import date, datetime

import joblib
import pandas as pd
from sqlalchemy.orm import Session

from app.modules.ai_engine.models import Prediction
from app.modules.ai_engine.schemas import PriceSuggestionRequest, PriceSuggestionResponse


class DynamicPricingEngine:
    """Computes bounded advisory markdown discounts (20%-60%) from urgency & surplus."""

    def suggest_price(self, data: PriceSuggestionRequest) -> PriceSuggestionResponse:
        fill_rate = min(data.quantity_remaining / max(data.original_quantity, 1), 1.0)
        urgency = max(0.0, min(1.0, 1.0 - (data.minutes_to_deadline / 180.0)))

        base_discount = 0.20
        urgency_discount = urgency * 0.30
        surplus_discount = fill_rate * 0.15

        total_discount = min(base_discount + urgency_discount + surplus_discount, 0.60)
        suggested_price = round(data.original_price * (1.0 - total_discount), 2)
        urgency_level = "high" if urgency > 0.7 else "medium" if urgency > 0.3 else "low"

        return PriceSuggestionResponse(
            suggested_price=suggested_price,
            discount_percent=round(total_discount * 100.0, 1),
            urgency_level=urgency_level,
        )


class DemandInferenceService:
    """Loads exported XGBoost model artifacts or reads stored forecasts."""

    def __init__(self, db: Session, model_path: str | None = None) -> None:
        self.db = db
        self._model = joblib.load(model_path) if model_path else None

    def get_latest_forecast(self, seller_id: str, forecast_date: date) -> Prediction | None:
        return (
            self.db.query(Prediction)
            .filter(Prediction.seller_id == seller_id, Prediction.forecast_date == forecast_date)
            .order_by(Prediction.created_at.desc())
            .first()
        )

    def predict_inline(self, forecast_dt: datetime) -> int:
        if self._model is None:
            return 0
        features = pd.DataFrame(
            [
                {
                    "day_of_week": forecast_dt.weekday(),
                    "hour": forecast_dt.hour,
                    "is_weekend": 1 if forecast_dt.weekday() >= 5 else 0,
                    "month": forecast_dt.month,
                }
            ]
        )
        return max(0, int(self._model.predict(features)[0]))
