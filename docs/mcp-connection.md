# AnnSetu — Model Context Protocol (MCP) Connections (`mcp-connection.md`)

> Architecture and configuration for exposing AnnSetu tools, data sources, and workflows over **Model Context Protocol (MCP)** for both the **AI Seller Assistant** and **developer/operations agents**.

---

## 1. Purpose of MCP in AnnSetu

AnnSetu uses MCP to give LLM agents standardized, permission-scoped access to live operational tools without hardcoding brittle glue code:

1. **Product Runtime (Seller Assistant MCP):** Allows the in-dashboard OpenAI Seller Assistant to inspect a seller's *own* active listings, ingredient expiry batches, demand forecasts, and dynamic pricing suggestions safely.
2. **Developer & Ops Tooling (Workspace MCP):** Enables coding/ops agents to query local Postgres/PostGIS schemas, run health checks, and inspect FSSAI verification queues during development.

---

## 2. AnnSetu MCP Server Design (`annsetu-mcp`)

A lightweight Python MCP server (using the official `mcp` / `FastMCP` SDK) exposes read/advisory tools scoped by authenticated `seller_id` or `admin` context.

### 2.1 Exposed MCP Tools

| Tool Name | Scope | Inputs | Description |
|---|---|---|---|
| `get_seller_summary` | `seller` | `seller_id`, `days=7` | Returns orders, revenue, kg saved, and top-selling items |
| `get_expiring_batches` | `seller` | `seller_id`, `within_hours=48` | Lists `inventory_batches` nearing `use_by` deadline |
| `suggest_surplus_price` | `seller` | `listing_id` | Invokes `DynamicPricingEngine.suggest_price()` with live stock & time remaining |
| `get_demand_forecast` | `seller` | `seller_id`, `date` | Reads `predictions` table for tomorrow's expected demand |
| `find_ecosous_matches` | `seller` | `seller_id`, `ingredient`, `qty`, `radius_km` | Runs `ExchangeMatcher` against nearby surplus ingredient offers |
| `check_nearby_supply` | `admin` / `ngo` | `lat`, `lng`, `radius_km` | Queries PostGIS for active listings or pending donations |

### 2.2 Exposed MCP Resources
- `annsetu://schema/core` — Read-only database table & column metadata.
- `annsetu://compliance/fssai-2019` — Summary rules for safe surplus food holding times and labeling.

---

## 3. Sample MCP Server Implementation (`backend/app/mcp_server.py`)

```python
from mcp.server.fastmcp import FastMCP
from app.database import SessionLocal
from app.ml.pricing_engine import DynamicPricingEngine
from app.models.food_listing import FoodListing

mcp = FastMCP("AnnSetu Assistant")

@mcp.tool()
def suggest_surplus_price(listing_id: str, seller_id: str) -> dict:
    """Compute an AI dynamic discount recommendation for a seller's active listing."""
    db = SessionLocal()
    try:
        listing = (
            db.query(FoodListing)
            .filter(FoodListing.id == listing_id, FoodListing.seller_id == seller_id)
            .first()
        )
        if not listing:
            return {"error": "Listing not found for this seller"}

        engine = DynamicPricingEngine()
        minutes_left = max(0, int((listing.pickup_deadline - listing.created_at).total_seconds() // 60))
        return engine.suggest_price(
            original_price=float(listing.original_price),
            quantity_remaining=listing.quantity_remaining,
            original_quantity=listing.quantity,
            minutes_to_deadline=minutes_left,
            predicted_demand=listing.quantity,
        )
    finally:
        db.close()
```

---

## 4. Client Connection Configuration (`mcp.json`)

For local development or IDE agent integration (e.g., Antigravity / Claude / Cursor):

```json
{
  "mcpServers": {
    "annsetu-local": {
      "command": "python",
      "args": ["-m", "app.mcp_server"],
      "cwd": "C:/Users/harsh/OneDrive/Desktop/AnnSetu/backend",
      "env": {
        "DATABASE_URL": "postgresql+psycopg2://annsetu_user:annsetu_pass@localhost:5432/annsetu",
        "REDIS_URL": "redis://localhost:6379/0"
      }
    },
    "postgres-readonly": {
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-postgres", "postgresql://annsetu_readonly:pass@localhost:5432/annsetu"]
    }
  }
}
```

---

## 5. MCP Security & Isolation Guardrails

1. **Tenant Isolation:** Every runtime tool invoked by the Seller Assistant MUST receive `seller_id` from the verified server session—never from raw user prompt text.
2. **Read/Advisory First:** Keep MCP tools read-only or advisory (`suggest_*`) by default. Destructive mutations (cancelling orders, issuing refunds, verifying FSSAI) must go through explicit REST endpoints with human confirmation.
3. **Database Least Privilege:** Connect external/IDE Postgres MCP servers using a dedicated `annsetu_readonly` DB role with `SELECT` permissions only on non-PII tables.
