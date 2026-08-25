'use client'
import SiteNavbar from '@/components/site-navbar'
import SiteFooter from '@/components/site-footer'
import { useCart } from '@/components/cart-provider'
import productData from '@/data/products.json'
import '../hexpo-theme.css'

const RC = { common: 'r-common', rare: 'r-rare', legendary: 'r-legendary' }

export default function ShopPage() {
  const { add } = useCart()

  const handleAdd = (spell) => {
    add({
      id: spell.id,
      name: spell.name,
      price: Number(spell.price.replace('$', '')),
    })
  }

  return (
    <div className="hexpo-theme min-h-screen">
      <SiteNavbar />
      <div className="max-w-7xl mx-auto px-4 md:px-6 py-16">
        <p className="neon-pink uppercase tracking-widest text-xs">The Apothecary</p>
        <h1 className="font-display text-4xl md:text-5xl mt-3">Shop the Ritual</h1>

        <div className="spells-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '2rem', marginTop: '2.5rem' }}>
          {productData.spells.map((sp) => (
            <div className="spell-card" key={sp.id}>
              <div className="spell-image-wrap">
                <img className="spell-image" src={sp.img} alt={sp.name} loading="lazy" />
              </div>
              <div className="spell-body">
                <span className={`spell-rarity ${RC[sp.rarity]}`}>{sp.rarity}</span>
                <div className="spell-name">{sp.name}</div>
                <div className="spell-desc">{sp.desc}</div>
                <div className="spell-bundle">{sp.bundle}</div>
                <div className="spell-tags">
                  {sp.tags.map((t) => <span className="tag" key={t}>{t}</span>)}
                </div>
                <div className="spell-footer">
                  <span className="spell-price">{sp.price}</span>
                  <button className="btn-add" onClick={() => handleAdd(sp)}>add to bag</button>
                </div>
              </div>
            </div>
          ))}

          <div className="spell-card coming-soon">
            <div className="spell-image-wrap">
              <img className="spell-image" src={productData.comingSoon.img} alt={productData.comingSoon.name} loading="lazy" />
            </div>
            <div className="spell-body">
              <span className="spell-rarity r-soon">coming soon</span>
              <div className="spell-name">{productData.comingSoon.name}</div>
              <div className="spell-desc">{productData.comingSoon.desc}</div>
              <div className="soon-note">// follow the shop or check back — new jars post here first //</div>
            </div>
          </div>
        </div>

        <h2 className="font-display text-2xl md:text-3xl mt-20 mb-8">Apparel</h2>
        <div className="shirts-grid" style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))', gap: '2rem' }}>
          {productData.shirts.map((sh) => (
            <div className="shirt-card" key={sh.id}>
              <div className="shirt-preview" style={{ background: sh.bg }}>{sh.emoji}</div>
              <div className="shirt-body">
                <div className="shirt-name">{sh.name}</div>
                <div className="shirt-tagline">{sh.tagline}</div>
                <div className="shirt-fulfil">// fulfilled &amp; shipped by our print partner //</div>
                <div className="size-row">
                  {sh.sizes.map((s) => <button className="size-btn" key={s}>{s}</button>)}
                </div>
                <div className="shirt-footer">
                  <span className="shirt-price">{sh.price}</span>
                  <a href={sh.merchizeUrl} target="_blank" rel="noreferrer" className="btn-merch">shop now</a>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
      <SiteFooter />
    </div>
  )
}
