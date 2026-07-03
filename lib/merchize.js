/**
 * Merchize fulfillment API helper.
 *
 * Required env vars:
 *   MERCHIZE_BASE_URL        — from Merchize Dashboard > Integrations > API
 *   MERCHIZE_ACCESS_TOKEN    — JWT access token
 *   MERCHIZE_API_KEY         — API key (used as Bearer token for order imports)
 */

function getMerchizeConfig() {
  const baseUrl = process.env.MERCHIZE_BASE_URL
  const apiKey  = process.env.MERCHIZE_API_KEY

  if (!baseUrl || !apiKey) {
    const err = new Error(
      'Merchize is not configured. Set MERCHIZE_BASE_URL and MERCHIZE_API_KEY in your environment variables.'
    )
    err.code = 'NO_MERCHIZE_CONFIG'
    throw err
  }

  return { baseUrl: baseUrl.replace(/\/$/, ''), apiKey }
}

/**
 * Push a fulfilled order to Merchize.
 *
 * @param {object} order  - Supabase order row
 * @param {object} stripeSession - Stripe checkout.session object
 * @param {Array}  products      - Product rows from Supabase for items in this order
 */
export async function sendOrderToMerchize(order, stripeSession, products) {
  const { baseUrl, apiKey } = getMerchizeConfig()

  const shipping = stripeSession.shipping_details ?? stripeSession.customer_details ?? {}
  const addr = shipping.address ?? {}

  // Build line items — only include products that have a merchize_product_id set
  const productMap = Object.fromEntries(products.map(p => [p.id, p]))
  const items = []

  for (const item of (order.items || [])) {
    // order.items comes from Stripe line items (name/qty/price)
    // We match back to Supabase product via the cart_items metadata
    const cartItems = stripeSession.metadata?.cart_items
      ? JSON.parse(stripeSession.metadata.cart_items)
      : []

    const cartItem = cartItems.find(ci => {
      const p = productMap[ci.id]
      return p && p.name === item.name
    })

    if (!cartItem) continue
    const product = productMap[cartItem.id]
    if (!product?.merchize_product_id) continue // skip products not linked to Merchize

    items.push({
      name: product.name,
      product_id: product.merchize_product_id,
      sku: product.sku || product.slug,
      merchize_sku: product.merchize_sku || product.sku || '',
      quantity: cartItem.qty,
      price: product.price,
      currency: 'USD',
      image: product.hero_image || '',
    })
  }

  if (items.length === 0) {
    console.log('Merchize: no items with merchize_product_id — skipping fulfillment push')
    return { skipped: true }
  }

  const payload = {
    order_id: order.id,
    identifier: 'hexpose',
    shipping_info: {
      full_name: shipping.name || order.customer_name || '',
      address_1: addr.line1 || '',
      address_2: addr.line2 || '',
      city: addr.city || '',
      state: addr.state || '',
      postcode: addr.postal_code || '',
      country: addr.country || 'US',
      email: order.customer_email || '',
      phone: stripeSession.customer_details?.phone || '',
    },
    items,
  }

  const res = await fetch(`${baseUrl}/api/orders/import`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${apiKey}`,
    },
    body: JSON.stringify(payload),
  })

  const data = await res.json().catch(() => ({}))

  if (!res.ok) {
    throw new Error(`Merchize API error ${res.status}: ${JSON.stringify(data)}`)
  }

  return data
}
