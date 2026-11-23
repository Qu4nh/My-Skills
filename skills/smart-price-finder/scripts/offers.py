"""Batch discovery and rank compact Vietnamese shopping observations."""

import argparse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
import json
import re
import sys
import unicodedata
from urllib.parse import unquote_plus, urlsplit, urlunsplit


TRACKING_KEYS = {"fbclid", "gclid", "msclkid"}
AMOUNT = re.compile(r"[0-9]+|[0-9]{1,3}([., ])[0-9]{3}(?:\1[0-9]{3})*")
CURRENCY = re.compile(r"^(?:vnd|đồng|₫|đ)\s*|\s*(?:vnd|đồng|₫|đ)$")


def clean(value):
    if not isinstance(value, str):
        return ""
    return " ".join(unicodedata.normalize("NFKC", value).split())


def normalized(value):
    return clean(value).casefold()


def vnd(value):
    """Read one exact amount. Ranges, percentages and shorthand stay unknown."""
    if type(value) is int:
        return value if value >= 0 else None
    number = CURRENCY.sub("", normalized(value), count=1)
    if not AMOUNT.fullmatch(number):
        return None
    return int(re.sub(r"[., ]", "", number))


def url_key(value):
    if not isinstance(value, str) or re.search(r"\s", value) or "\\" in value:
        return ""
    try:
        url = urlsplit(value)
        if url.scheme not in {"http", "https"} or not url.hostname or url.username is not None:
            return ""
        query = []
        for param in url.query.split("&"):
            key = unquote_plus(param.partition("=")[0]).casefold()
            if key and not key.startswith("utm_") and key not in TRACKING_KEYS:
                query.append(param)
        return urlunsplit((url.scheme, url.netloc.lower(), url.path or "/", "&".join(query), url.fragment))
    except ValueError:
        return ""


def model_pattern(models):
    aliases = []
    for model in models:
        parts = re.split(r"[\s_-]+", model)
        aliases.append(r"[\s_-]*".join(re.escape(part) for part in parts))
    return re.compile(r"(?<![^\W_])(?:" + "|".join(aliases) + r")(?![^\W_])")


def shortlist(candidates, models, terms, offset, limit):
    pattern = model_pattern(models)
    unique = {}
    for candidate in candidates:
        platform = normalized(candidate.get("platform"))
        key = url_key(candidate.get("url"))
        title = normalized(candidate.get("title"))
        if not (platform and key and title):
            continue
        # A headline amount can order leads within a relevance band.
        price = vnd(candidate.get("headline_price"))
        seller = normalized(candidate.get("seller_id")) or normalized(candidate.get("shop"))
        score = (not bool(pattern.search(title)), -sum(term in title for term in terms),
                 price is None, price if price is not None else 0, key, seller)
        identity = (platform, key, seller)
        if identity not in unique or score < unique[identity][0]:
            unique[identity] = (score, candidate)

    by_source = defaultdict(list)
    for identity, entry in unique.items():
        by_source[identity[0]].append(entry)
    for entries in by_source.values():
        entries.sort(key=lambda entry: entry[0])
    # Give each source a slot before taking another row from the same source.
    interleaved = sorted(
        (index, score, source, candidate)
        for source, entries in by_source.items()
        for index, (score, candidate) in enumerate(entries)
    )
    end = offset + limit
    return {
        "candidates": [candidate for _, _, _, candidate in interleaved[offset:end]],
        "per_source": dict(sorted((key, len(value)) for key, value in by_source.items())),
        "next_offset": end if end < len(interleaved) else None,
    }


def timestamp(value):
    try:
        date = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return date if date.tzinfo else None
    except (AttributeError, ValueError):
        return None


def identity_problem(identity, target, models):
    if not isinstance(identity, dict):
        return "identity_unverified"
    fields = {
        "kind": normalized(target.get("kind", "product")),
        "condition": normalized(target.get("condition", "new")),
    }
    for field, expected in fields.items():
        actual = normalized(identity.get(field))
        if not actual:
            return "identity_unverified"
        if actual != expected:
            return "identity_mismatch"
    model = normalized(identity.get("model"))
    attributes = identity.get("attributes")
    if not isinstance(attributes, dict):
        return "identity_unverified"
    if model and model not in models:
        return "identity_mismatch"
    wanted = target.get("attributes", {})
    actual = {normalized(key): normalized(value) for key, value in attributes.items()}
    for key, value in wanted.items():
        found = actual.get(normalized(key))
        if found and found != normalized(value):
            return "identity_mismatch"
    if not model or any(not actual.get(normalized(key)) for key in wanted):
        return "identity_unverified"
    return None


def resolve_offer(offer, target, models, context):
    evidence = offer.get("evidence")
    if not isinstance(evidence, dict):
        evidence = {}
    problem = identity_problem(offer.get("identity"), target, models)
    if problem or not clean(evidence.get("sku")):
        return None, problem or "identity_unverified"
    if offer.get("stock") != "in_stock":
        reason = "out_of_stock" if offer.get("stock") == "out_of_stock" else "stock_unverified"
        return None, reason
    prices = {
        name: vnd(offer.get(name)) if clean(evidence.get(name)) else None
        for name in ("subtotal", "shipping", "fees", "discount", "checkout_total")
    }
    subtotal = prices["subtotal"]
    if subtotal is None or subtotal == 0:
        return None, "sku_price_unverified"

    result = {
        key: offer[key] for key in ("platform", "shop", "url", "variant", "observed_at")
    }
    result.update({key: value for key, value in prices.items() if key != "checkout_total"})
    result.update(
        total=None, status="verified_sku_price", confidence="medium",
        total_source=None, evidence=evidence,
    )
    for note in ("bait_reason", "promo_note"):
        if clean(offer.get(note)):
            result[note] = clean(offer[note])
    headline = vnd(offer.get("headline_price"))
    if headline is not None and headline * context["quantity"] < subtotal:
        result["lower_headline_unit_price"] = headline

    missing = [key for key in ("shipping", "fees", "discount") if prices[key] is None]
    checkout = prices["checkout_total"]
    if missing and checkout is None:
        result["missing"] = missing
        return result, None

    known_charges = subtotal + (prices["shipping"] or 0) + (prices["fees"] or 0)
    discount = prices["discount"]
    component_balance = known_charges - (discount or 0)
    if not missing:
        consistent = not clean(evidence.get("checkout_total")) or checkout == component_balance
        total = component_balance
    else:
        # The payable total can establish the price even with an incomplete breakdown.
        below_floor = discount is not None and checkout < component_balance
        above_ceiling = prices["shipping"] is not None and prices["fees"] is not None and checkout > known_charges
        consistent = not (below_floor or above_ceiling)
        total = checkout
    if not consistent or total < 0:
        result["missing"] = ["reconcile_total"]
        return result, None
    result.update(
        total=total, status="verified_total", confidence="high",
        total_source="checkout" if checkout is not None else "components",
    )
    if missing:
        result["missing"] = missing
    return result, None


def seller_key(offer):
    if merchant := normalized(offer.get("merchant_id")):
        return ("merchant", merchant)
    seller = normalized(offer.get("seller_id")) or normalized(offer.get("shop"))
    return ("platform", normalized(offer.get("platform")), seller)


def rank(offers, target, models, context, as_of, max_age, limit):
    latest = {}
    excluded = Counter()
    for offer in offers:
        date = timestamp(offer.get("observed_at"))
        if date is None or date > as_of or as_of - date > max_age:
            excluded["stale_or_invalid_time"] += 1
            continue
        platform = normalized(offer.get("platform"))
        url = url_key(offer.get("url"))
        variant = normalized(offer.get("variant"))
        shop = normalized(offer.get("shop"))
        if not all((platform, url, variant, shop, clean(offer.get("context_id")))):
            excluded["missing_listing_metadata"] += 1
            continue
        if (offer.get("context_id") != context["id"] or type(offer.get("quantity")) is not int
                or offer["quantity"] != context["quantity"]):
            excluded["context_mismatch"] += 1
            continue
        seller = normalized(offer.get("seller_id")) or shop
        snapshot = (platform, url, seller, variant, context["id"], context["quantity"])
        if snapshot not in latest or date >= latest[snapshot][0]:
            latest[snapshot] = (date, offer)

    verified = []
    partial = []
    for date, offer in latest.values():
        result, reason = resolve_offer(offer, target, models, context)
        if reason:
            excluded[reason] += 1
        elif result["total"] is None:
            partial.append((result["subtotal"], -date.timestamp(), seller_key(offer), result))
        else:
            verified.append((result["total"], result["total_source"] != "checkout",
                             -date.timestamp(), seller_key(offer), result))

    tables = []
    for records in (verified, partial):
        seen = set()
        rows = []
        for *_, seller, result in sorted(records, key=lambda row: row[:-1]):
            if seller not in seen:
                seen.add(seller)
                rows.append(result)
        tables.append(rows[:limit])
    return {"top": tables[0], "partial": tables[1], "excluded": dict(sorted(excluded.items()))}


def read_records(data, key):
    records = data.get(key, [])
    if not isinstance(records, list) or any(not isinstance(row, dict) for row in records):
        raise ValueError(f"{key} must be an array of objects")
    return records


def run(args):
    if args.input == "-":
        data = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
    else:
        with open(args.input, encoding="utf-8-sig") as stream:
            data = json.load(stream)
    if not isinstance(data, dict):
        raise ValueError("input must be a JSON object")
    target = data.get("target")
    if not isinstance(target, dict) or not isinstance(target.get("models"), list):
        raise ValueError("target.models must be an array of exact identifiers or aliases")
    models = {normalized(model) for model in target["models"]} - {""}
    if not models:
        raise ValueError("target.models must include at least one identifier or alias")
    if args.mode == "shortlist":
        terms = target.get("terms", [])
        if not isinstance(terms, list):
            raise ValueError("target.terms must be an array")
        return shortlist(read_records(data, "candidates"), sorted(models),
                         {normalized(term) for term in terms} - {""}, args.offset, args.limit or 12)

    context = data.get("context")
    attributes = target.get("attributes", {})
    if not isinstance(attributes, dict) or any(
        not normalized(key) or not normalized(value) for key, value in attributes.items()
    ):
        raise ValueError("target.attributes must map names to nonempty text values")
    if (not isinstance(context, dict) or not clean(context.get("id"))
            or type(context.get("quantity")) is not int or context["quantity"] < 1):
        raise ValueError("context needs an id and a positive integer quantity")
    as_of = timestamp(args.as_of) if args.as_of else datetime.now(timezone.utc)
    if as_of is None:
        raise ValueError("--as-of must include a timezone")
    return rank(read_records(data, "offers"), target, models, context, as_of,
                timedelta(minutes=args.max_age_minutes), args.limit or 5)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("shortlist", "rank"))
    parser.add_argument("input", help="UTF-8 JSON file, or - for stdin")
    parser.add_argument("--limit", type=int)
    parser.add_argument("--offset", type=int, default=0, help="Shortlist cursor")
    parser.add_argument("--as-of", help="Rank as of this ISO 8601 timestamp")
    parser.add_argument("--max-age-minutes", type=int, default=30)
    args = parser.parse_args()
    if (args.limit is not None and args.limit < 1) or args.offset < 0 or args.max_age_minutes < 1:
        parser.error("limit and max age must be positive and offset cannot be negative")
    try:
        result = run(args)
    except (OSError, ValueError, OverflowError) as error:
        parser.exit(2, f"{parser.prog}: {error}\n")
    # ASCII JSON is portable across terminals and decodes losslessly to Vietnamese.
    print(json.dumps(result, separators=(",", ":")))


if __name__ == "__main__":
    main()
