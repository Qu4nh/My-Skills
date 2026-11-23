// Evaluate in an authorized browser page. Pass only selectors grounded in the UI.
((config) => {
  const compact = (value, limit = 180) => {
    if (typeof value !== "string" && typeof value !== "number") return null;
    const text = String(value).replace(/\s+/g, " ").trim();
    return text ? text.slice(0, limit) : null;
  };
  const visible = (element) => (
    element.getClientRects().length > 0
    && getComputedStyle(element).visibility === "visible"
  );
  const field = (root, selector) => {
    if (!selector) return null;
    for (const element of root.querySelectorAll(selector)) {
      if (!visible(element)) continue;
      const text = compact(element.innerText ?? element.textContent);
      if (text) return text;
    }
    return null;
  };

  if (config.cards) {
    const cards = [];
    for (const card of document.querySelectorAll(config.cards)) {
      if (!visible(card)) continue;
      const anchor = card.matches(config.link ?? "a[href]")
        ? card
        : card.querySelector(config.link ?? "a[href]");
      if (!anchor?.href || !/^https?:\/\//i.test(anchor.href)) continue;
      const title = field(card, config.title) ?? compact(anchor.innerText);
      if (!title) continue;
      cards.push({
        url: anchor.href,
        title,
        shop: field(card, config.shop),
        headline_price: field(card, config.headline_price),
      });
      if (cards.length === 40) break;
    }
    return { cards };
  }

  const fields = {};
  for (const name of [
    "shop", "variant", "model", "stock", "subtotal", "headline_price",
    "shipping", "fees", "discount", "checkout_total",
  ]) {
    const text = field(document, config[name]);
    if (text) fields[name] = text;
  }

  // Checkout extraction uses only explicitly configured, non-sensitive fields.
  if (config.includeStructured === false) return { fields };

  const products = [];
  const projectOffer = (offer) => {
    if (!offer || typeof offer !== "object") return null;
    return {
      price: compact(offer.price),
      low: compact(offer.lowPrice),
      high: compact(offer.highPrice),
      currency: compact(offer.priceCurrency, 12),
      availability: compact(offer.availability, 80),
      sku: compact(offer.sku, 80),
      seller: compact(offer.seller?.name, 80),
    };
  };
  const visit = (node, depth = 0) => {
    if (!node || typeof node !== "object" || depth > 5 || products.length >= 6) return;
    if (Array.isArray(node)) {
      for (const child of node.slice(0, 24)) visit(child, depth + 1);
      return;
    }
    const types = [node["@type"]].flat();
    if (types.some((type) => typeof type === "string" && /(?:^|\/)Product(?:Group)?$/.test(type))) {
      products.push({
        name: compact(node.name),
        brand: compact(node.brand?.name ?? node.brand, 80),
        model: compact(node.model?.name ?? node.model, 80),
        mpn: compact(node.mpn, 80),
        gtin: compact(node.gtin ?? node.gtin14 ?? node.gtin13 ?? node.gtin12 ?? node.gtin8, 32),
        sku: compact(node.sku, 80),
        offers: [node.offers].flat().slice(0, 3).map(projectOffer).filter(Boolean),
      });
    }
    visit(node["@graph"], depth + 1);
    visit(node.mainEntity, depth + 1);
    visit(node.hasVariant, depth + 1);
  };
  for (const script of [...document.querySelectorAll('script[type="application/ld+json"]')].slice(0, 12)) {
    if (script.textContent.length > 200_000) continue;
    try {
      visit(JSON.parse(script.textContent));
    } catch {
      // A malformed data island should not prevent reading the rest of the page.
    }
  }

  return { title: field(document, config.title ?? "h1"), fields, structured: products };
})(typeof priceFinderSelectors === "undefined" ? {} : priceFinderSelectors)
