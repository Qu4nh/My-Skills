---
name: smart-price-finder
description: Find the lowest verified prices for a product in Vietnam from a name, model or SKU, photo, or link. Use for shopping comparisons across Shopee, Lazada, TikTok Shop, Tiki, and other stores when variant identity, teaser prices, shipping, and actually applicable vouchers affect the amount payable.
---

# Smart Price Finder

Find 3–5 distinct sellers with the best comparable prices for the requested SKU. Prioritize accuracy, coverage, token use, then speed. Reply in the user's language and default to the Vietnamese market and VND.

## Use the tools available in the current session

- **Browser or desktop automation available.** Prefer Vercel `agent-browser` for permitted browser interactions and targeted extraction. Use `agent-desktop` for permitted native surfaces when needed. Read [browser access and extraction](references/browser-access.md) if available. Use the bundled scripts when the host can run them.
- **Web search available.** Run the same comparison with web search and permitted public product pages. Keep a compact table of candidates and observed fields when scripts are unavailable. User-provided screenshots can establish the selected variant, shipping and final payable total under the stated purchase context.
- **User-provided evidence available.** Compare what can be established from the supplied listing details, excerpts and images. State the scope of sources and ask for the smallest missing detail when it could change the result. Links and search excerpts can locate a listing. Verification requires current evidence tied to the selected SKU and purchase context.

Respect platform access rules in every session. If login, CAPTCHA or access restrictions prevent retrieval, continue with permitted sources or user-provided evidence and disclose the gap.

## Identify the item

- Use the manufacturer's model, MPN, GTIN, ISBN or another stable identifier and the attributes that define the requested SKU. Use an authorized user-provided link as an identity lead and resolve observable selected options. For images, try local OCR or a barcode reader first, then use vision for unreadable labels or ambiguous products. Use public manufacturer or retailer evidence to disambiguate.
- Record condition, edition or region, size, color, capacity, pack size, warranty, and bundle contents when they affect the comparison. A marketplace's seller SKU is local to that listing unless independently mapped. Ask one focused question if meaningful variants remain ambiguous after discovery, or present distinct variants when helpful. Keep each price comparison on one target and purchase quantity.
- Default to one new standalone retail unit unless the request implies a different item, condition or quantity. Use the user's delivery area and payment or voucher context when available. If delivery context is missing, proceed with an explicitly shown public shipping charge when available and give SKU-price results for the rest. Ask for the minimum delivery locality only if it is needed to determine the outcome.

## Discover broadly and verify selectively

1. When search is available, search for the exact model/code, a brand and model-name query, and useful aliases or Vietnamese spelling variants. Attempt discovery for Shopee, Lazada, TikTok Shop, Tiki, and relevant official or specialist retailers. Use separate domain queries when broad search overlooks a source. Track coverage, including sources that yielded only leads or were unavailable.
2. Gather compact candidate records, deduplicate listings, and pick candidates from different sources for each verification batch. Search results, headline prices and JSON-LD offers are leads. Keep enough candidates to check different sellers and cheap outliers. When the bundled scripts can run, use `scripts/offers.py shortlist` and parse structured fields with code. Use reasoning for unresolved identity, variant, seller, or promotion interpretation.
3. For promising listings, verify the complete selected variant, seller, availability, quantity and current item subtotal. Check whether cheaper options correspond to accessories, gifts, deposits, samples, refill packs, different capacity, used items, or incompatible bundles. A headline below the selected SKU price needs an explanation when the cause is observable. Reject mismatched offers and keep ambiguous offers outside the verified results.
4. Verify shipping, compulsory fees and actual combined voucher savings under a comparable delivery, quantity and payment context. Prefer an authorized read-only order preview or user-supplied checkout evidence when available. Check eligibility, minimum spend, discount caps, expiration, payment restrictions and stacking. Ignore unconfirmed savings and use a confirmed payable baseline if available. Deduct shipping reductions once. Exclude future cashback, points and the value of gifts from the amount payable. Never place an order, claim a voucher, or change account state during price research without explicit user authorization.
5. Reuse fresh compact observations within the task for the same listing, seller, variant and purchase context. Calculate total payable as the confirmed SKU subtotal plus shipping and compulsory fees, minus verified discounts. An explicit checkout total can establish the price for the same context even if some components are unitemized. Mark unknown costs explicitly. Run `scripts/offers.py rank` when available and use [offer records and ranking](references/offer-records.md) for its schema and cache keys. Keep exploring viable challengers after finding three offers. Stop early when the requested sources have been attempted and remaining candidates are exhausted or reliable lower bounds rule out a change in the top results. Headline and snippet prices do not establish such bounds. If access or time ends the search, disclose the gap and limit the claim to offers checked.

## Report the prices

- Show the target SKU, purchase quantity, delivery and payment assumptions, and time of verification. Present up to five verified sellers in ascending total payable, or fewer when evidence supports fewer. Include each shop, platform, direct product link, selected variant, item subtotal, shipping, fees, applied discount, total, confidence, and verification status. Mark breakdown fields that a verified checkout total does not itemize. Prefer seller and warranty evidence when totals tie.
- If total payable is unresolved, show confirmed SKU and item prices in a separate compact table with the missing cost or condition. Label search-only leads as unverified and include them only when useful. Identify pricing traps with the observed headline, selected price, and reason when known.
- Summarize coverage and material gaps. If an inaccessible source could change the result, say so and give the user the candidate link or exact information needed to verify it.
