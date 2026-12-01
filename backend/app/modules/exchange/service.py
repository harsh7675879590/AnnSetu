"""EcoSous B2B hyperlocal ingredient exchange matching engine."""

from typing import Any

from app.integrations.maps.geocoder import haversine_km
from app.modules.exchange.schemas import IngredientOffer


class ExchangeMatcher:
    """Matches surplus ingredient offers with nearby buyers using freshness, distance, and qty."""

    def find_matches(
        self,
        need: IngredientOffer,
        offers: list[IngredientOffer],
        max_distance_km: float = 5.0,
    ) -> list[dict[str, Any]]:
        matches: list[dict[str, Any]] = []
        for offer in offers:
            if offer.seller_id == need.seller_id:
                continue
            if offer.ingredient.strip().lower() != need.ingredient.strip().lower():
                continue
            if offer.quantity < need.quantity * 0.5:
                continue

            dist = haversine_km(need.lat, need.lng, offer.lat, offer.lng)
            if dist > max_distance_km:
                continue

            freshness_score = min(offer.use_by_hours / 48.0, 1.0)
            proximity_score = 1.0 - (dist / max_distance_km)
            qty_match_score = min(offer.quantity / need.quantity, 1.0)
            total_score = (
                freshness_score * 0.4 + proximity_score * 0.4 + qty_match_score * 0.2
            )

            matches.append(
                {
                    "offer": offer.model_dump(),
                    "distance_km": round(dist, 2),
                    "score": round(total_score, 3),
                }
            )

        return sorted(matches, key=lambda x: x["score"], reverse=True)
