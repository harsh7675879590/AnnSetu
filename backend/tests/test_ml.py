"""Unit tests for DynamicPricingEngine and EcoSous ExchangeMatcher."""

from app.modules.ai_engine.schemas import PriceSuggestionRequest
from app.modules.ai_engine.service import DynamicPricingEngine
from app.modules.exchange.schemas import IngredientOffer
from app.modules.exchange.service import ExchangeMatcher


def test_dynamic_pricing_respects_bounds() -> None:
    engine = DynamicPricingEngine()
    res = engine.suggest_price(
        PriceSuggestionRequest(
            original_price=200.0,
            quantity_remaining=10,
            original_quantity=10,
            minutes_to_deadline=5,
            predicted_demand=2,
        )
    )
    assert 20.0 <= res.discount_percent <= 60.0
    assert res.suggested_price == 80.0
    assert res.urgency_level == "high"


def test_exchange_matcher_filters_self_and_distant_offers() -> None:
    matcher = ExchangeMatcher()
    need = IngredientOffer(
        seller_id="seller-a",
        ingredient="Potatoes",
        quantity=6.0,
        unit="kg",
        use_by_hours=24.0,
        lat=23.0225,
        lng=72.5714,
        price_per_unit=25.0,
    )
    offers = [
        IngredientOffer(
            seller_id="seller-a",  # self match -> excluded
            ingredient="Potatoes",
            quantity=8.0,
            unit="kg",
            use_by_hours=48.0,
            lat=23.0225,
            lng=72.5714,
            price_per_unit=22.0,
        ),
        IngredientOffer(
            seller_id="seller-b",  # ~1.2 km away -> matched
            ingredient="potatoes",
            quantity=8.0,
            unit="kg",
            use_by_hours=36.0,
            lat=23.0300,
            lng=72.5800,
            price_per_unit=20.0,
        ),
        IngredientOffer(
            seller_id="seller-c",  # ~15 km away -> excluded
            ingredient="Potatoes",
            quantity=10.0,
            unit="kg",
            use_by_hours=48.0,
            lat=23.1500,
            lng=72.6500,
            price_per_unit=18.0,
        ),
    ]
    matches = matcher.find_matches(need, offers, max_distance_km=5.0)
    assert len(matches) == 1
    assert matches[0]["offer"]["seller_id"] == "seller-b"
    assert matches[0]["distance_km"] < 5.0
