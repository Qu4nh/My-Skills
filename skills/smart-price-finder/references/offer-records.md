# Offer records and ranking

Run the local helper with Python 3.8+ and one UTF-8 JSON document. It uses the standard library and makes no network requests. Use a task-local working file or pass JSON on stdin with `-`.

```sh
python scripts/offers.py shortlist observations.json --limit 12
python scripts/offers.py shortlist observations.json --offset 12 --limit 12
python scripts/offers.py rank observations.json --limit 5
```

Use `next_offset` against the same candidate set. If new results change that set, rebuild the shortlist and use the observation cache to skip fresh checks. Use `--as-of` with an ISO 8601 timestamp for deterministic replay. The default freshness window is 30 minutes. A shorter observed validity period, such as an expiring flash sale, also requires a refresh.

## Document fields

- `target.models` contains exact equivalent identifiers or verified full product-label aliases. `target.terms` contains optional search hints. `target.attributes` maps SKU-defining fields to canonical text values, for example `{"capacity":"256 GB","region":"VN"}`. Normalize equivalent units and values before writing records, preserving material distinctions. `target.kind` and `target.condition` default to `product` and `new`.
- `context` contains an opaque `id` and the requested integer `quantity`. Reuse the ID only within comparable conditions for delivery, payment, account eligibility and quantity. Use a new ID when a condition changes. Keep personal context outside the records.
- `candidates` contains `platform`, `url`, `title`, and optionally `headline_price`, `shop`, or `seller_id`. Omit the headline amount for ranges and uncertain currency. Keep links to distinct SKU or seller options. The shortlist removes common tracking duplicates from its lookup keys, retains variant parameters and rotates through sources.
- `offers` contains selected-variant observations. The example below is illustrative. The agent maps visible evidence to fields after verifying the meaning of each amount. An offer with unknown facts can still be recorded. Use null or omit missing fields.

```json
{
  "platform": "Retailer",
  "shop": "Example Store",
  "seller_id": "store-12",
  "url": "https://example.com/products/acme-x100?variant=256",
  "variant": "X100, 256 GB, VN",
  "observed_at": "2026-11-22T10:20:00+07:00",
  "identity": {
    "model": "X100",
    "kind": "product",
    "condition": "new",
    "attributes": {"capacity": "256 GB", "region": "VN"}
  },
  "stock": "in_stock",
  "context_id": "delivery-a-standard",
  "quantity": 1,
  "headline_price": 149000,
  "bait_reason": "The headline minimum is for the case-only option.",
  "subtotal": "5.490.000 ₫",
  "shipping": 28000,
  "fees": 0,
  "discount": 100000,
  "checkout_total": 5418000,
  "evidence": {
    "sku": "Model X100 and selected option 256 GB VN, new standalone device.",
    "subtotal": "Selected option, quantity 1, line subtotal 5.490.000 ₫.",
    "shipping": "Delivery estimate for the selected area 28.000 ₫.",
    "fees": "Order preview shows no compulsory fees.",
    "discount": "Order preview applies 100.000 ₫ retailer voucher to this SKU.",
    "checkout_total": "Order preview shows 5.418.000 ₫ payable."
  }
}
```

Use stable `seller_id` where available. Use an optional shared `merchant_id` across channels only when merchant identity is established. Observations for a shared cache key keep the newest record. Reuse the normalized listing URL, the same seller and canonical selected-variant label, context and quantity. Keep shared batches compact and avoid refetching fresh covered listings. Record a new out-of-stock or changed-price observation promptly. Never carry a voucher, stock claim or total into a changed context.

## Amounts and evidence

- Prices are whole VND, entered as integers or exact VND text. Use `subtotal` for the full requested quantity of the selected sellable variant. Use `headline_price` for a per-unit advertised starting amount when its basis is clear. A lower headline is a signal to investigate. Use `bait_reason` for an observed explanation and state when the cause is unresolved.
- Use `shipping` and `fees` for mandatory charges. Use `discount` for the combined verified savings that are not yet included in these components. Record net shipping or a shipping discount against gross shipping so the same reduction is counted once. Record `discount: 0` when the other observed amounts establish a payable baseline without a voucher. Use `promo_note` for optional savings with unresolved eligibility. An unavailable charge is unknown. An explicit zero needs evidence.
- For each asserted amount, include a short supporting observation in `evidence`. Record the selected variant or stable manufacturer identity in `evidence.sku`. Use `stock: "in_stock"` only for a currently orderable variant and quantity, and use `"out_of_stock"` for an observed stockout. Enter `checkout_total` only when the preview explicitly shows the amount payable for this seller, target line and purchase context. A matching checkout can verify the total with an incomplete breakdown. Resolve any discrepancy with known components before reporting it.
- `rank` returns `top` with verified totals, `partial` with verified SKU and subtotal plus unresolved cost components, and exclusion counts. The computed total is subtotal + shipping + mandatory fees − verified savings. Confidence is high for a verified total and medium for a verified SKU with an unresolved total. A distinct listing from a ranked seller can still surface in `partial` when its total is unresolved. For equal totals, the helper prefers checkout evidence, then recency. Use available seller and warranty evidence when explaining tied options.
- For early stopping, use a lower bound only with a confirmed floor for the exact SKU subtotal and a defensible ceiling on total eligible discounts under the same context. Include any known minimum mandatory charges. Keep checking candidates when an input to the bound is uncertain or when the bound equals the current cutoff.
