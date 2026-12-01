# AnnSetu — UI/UX Design Specification (`design.md`)

> Design philosophy, visual identity, user journeys, screen inventory, and component guidelines across Customer Mobile App, Seller Web Dashboard, and Admin Panel.

---

## 1. Design Philosophy

1. **Dignity First:** Visuals must feel like a modern, sustainable food discovery brand (clean typography, appetizing photography, crisp badges) — never charity-coded or cluttered.
2. **Urgency Without Panic:** Pickup deadlines and remaining portions use subtle countdown chips and warm amber/coral accents rather than aggressive flashing banners.
3. **3-Tap Checkout:** A customer opening the app should find a nearby meal, inspect safety/allergen details, and reserve it in 3 taps or fewer.
4. **Speed for Kitchens:** Sellers create a surplus listing in under **30 seconds** using saved templates, quick-select quantities, and auto-suggested discount prices.

---

## 2. Brand & Visual System

### 2.1 Color Palette
| Token | Hex | Usage |
|---|---|---|
| `--color-primary` | `#166534` (Deep Leaf Green) | Primary CTAs, brand mark, sustainability badges |
| `--color-primary-light` | `#DCFCE7` (Soft Mint) | Savings tags, "Fresh" / "Verified" pills |
| `--color-accent` | `#EA580C` (Warm Terracotta) | Discount percentages, urgent pickup countdowns |
| `--color-veg` | `#15803D` | Indian standard Vegetarian square-dot icon |
| `--color-nonveg` | `#B91C1C` | Indian standard Non-Vegetarian triangle-dot icon |
| `--color-bg` | `#FAF9F6` (Warm Off-White) | App canvas background |
| `--color-surface` | `#FFFFFF` | Cards, modals, bottom sheets |
| `--color-text-primary` | `#111827` | Headings, dish names, prices |
| `--color-text-secondary` | `#6B7280` | Distance, pickup window, metadata |
| `--color-border` | `#E5E7EB` | Card dividers, form inputs |

### 2.2 Typography
- **Web (Next.js + Tailwind):** `Plus Jakarta Sans` (headings) + `Inter` (UI/body) + `JetBrains Mono` (OTP codes, order IDs, metrics).
- **Mobile (React Native):** System SF Pro / Roboto with tabular numerals (`fontVariant: ['tabular-nums']`) for prices and countdown timers.

---

## 3. Core User Flows

### 3.1 Customer Discovery & Pickup Flow
```
[Open App] → [Grant GPS / Select Area] → [Browse Map or Feed (Veg / Budget filters)]
     │
     ▼
[Tap Listing Card] → [View Seller FSSAI Badge, Allergens, Pickup Window, Savings]
     │
     ▼
[Select Qty & Reserve] → [Pay via Razorpay UPI/Card OR Pay-at-Pickup]
     │
     ▼
[Order Confirmed + 6-Digit Pickup OTP] → [Push Reminder 20 mins before deadline]
     │
     ▼
[Arrive at Seller] → [Show OTP] → [Seller Confirms] → [Order Picked Up + Rate Meal]
```

### 3.2 Seller Listing & Fulfillment Flow
```
[Seller Login] → [Dashboard Overview] → [Click "+ Quick List Surplus"]
     │
     ▼
[Pick Saved Item or New] → [Set Qty, Discounted Price (or AI Suggestion), Pickup Deadline]
     │
     ▼
[Publish Listing (Live to Nearby Users)] → [Incoming Order Alert]
     │
     ▼
[Customer Arrives] → [Enter 6-Digit OTP] → [Order Marked "Picked Up" + Ledger Updated]
```

---

## 4. Screen & Page Inventory

### 4.1 Customer Mobile App (`frontend/mobile/src/screens/`)
| Screen | Key Elements |
|---|---|
| `LoginScreen` / `OTPScreen` | Phone input (`+91`), 6-digit OTP auto-read, terms acceptance |
| `HomeScreen` | Current location header, radius selector (`1–10 km`), horizontal category/diet chips (`All`, `Veg`, `Under ₹99`, `Ending Soon`), toggle between **List Feed** and **Interactive Map** |
| `ListingDetailScreen` | Hero food photo, original vs. discounted price strikethrough, `% OFF` badge, seller name + FSSAI Verified badge, pickup window, allergen info, `Reserve Now` sticky footer |
| `OrderConfirmScreen` | Quantity stepper, pickup instructions, Razorpay payment sheet trigger |
| `MyOrdersScreen` | Active vs. Past orders tabs, status stepper |
| `PickupCodeScreen` | Large monospace 6-digit `pickup_code`, seller address + "Open in Maps" deep link, countdown timer |
| `ProfileScreen` | Saved impact stats (Meals Rescued, ₹ Saved, CO₂e Avoided), notification preferences, help |

### 4.2 Seller Web Dashboard (`frontend/web/src/app/dashboard/`)
| Route | Key Elements |
|---|---|
| `/dashboard` | 4 KPI cards (Today's Orders, Surplus Revenue, Kg Saved, Active Listings), urgent pickup queue, waste risk alerts |
| `/dashboard/listings` | Active/Expired/Sold-Out tabs, quick quantity edit, early cancel action |
| `/dashboard/listings/new` | Guided form with veg/non-veg toggle, allergen tags, AI Dynamic Pricing preview chip |
| `/dashboard/orders` | Real-time order table, search by order ID, inline OTP verification modal |
| `/dashboard/analytics` | Demand forecast chart, sell-through rate, peak waste hours heatmap |
| `/dashboard/inventory` | Ingredient stock list, batch `use_by` expiry color indicators (green/amber/red), "Post to EcoSous Exchange" CTA |

### 4.3 Admin Panel (`frontend/web/src/app/admin/`)
| Route | Key Elements |
|---|---|
| `/admin/sellers` | Pending FSSAI verification table, document preview, Approve/Reject with mandatory reason |
| `/admin/listings` | Live feed moderation, flag/suspend listing controls |
| `/admin/donations` | NGO partner registry, donation safety status audit |

---

## 5. Key Reusable UI Components

1. **`ListingCard`:** Image thumbnail, Veg/Non-Veg mark, seller distance (`0.8 km`), pickup window (`8:30 PM – 9:30 PM`), remaining badge (`3 left`), strikethrough original price + bold discounted price.
2. **`PickupOTPCard`:** High-contrast card displaying the 6-digit OTP (`4 8 2 9 1 0`) with tap-to-copy and seller map directions.
3. **`FSSAIVerifiedBadge`:** Subtle green shield pill linking to seller's verified FSSAI registration number for consumer trust.
4. **`DynamicPriceChip`:** Seller-facing widget displaying AI-recommended discount % and urgency level (`low` / `medium` / `high`).

---

## 6. Accessibility & Responsiveness
- Minimum touch target size: `44x44 pt` (iOS) / `48x48 dp` (Android).
- WCAG AA contrast ratio (`>= 4.5:1`) for all price, allergen, and pickup deadline text.
- Dietary indicators (`Veg` / `Non-Veg`) always use distinct shapes (circle vs. triangle) in addition to color so color-blind users can distinguish them immediately.
- Seller web dashboard supports desktop (`>= 1280px`) and tablet (`>= 768px`) viewports for kitchen counter tablets.
