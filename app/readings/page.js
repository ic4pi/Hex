'use client'
import { useEffect, useState } from 'react'
import SiteNavbar from '@/components/site-navbar'
import SiteFooter from '@/components/site-footer'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Label } from '@/components/ui/label'
import { Loader2, Sparkles, Moon, Star, Clock } from 'lucide-react'
import { toast } from 'sonner'

const SERVICES = [
  { id: 'short', label: 'Short Reading', duration: '15 min', price: 33, description: 'A focused card pull for one question or area of your life.' },
  { id: 'full', label: 'Full Reading', duration: '45 min', price: 66, description: 'A deep-dive spread covering past, present, and future energies.' },
  { id: 'full-tea', label: 'Full Reading + Tea Leaves', duration: '45 min', price: 99, description: 'Full tarot spread plus a tea leaf reading for layered insight.' },
]

export default function ReadingsPage() {
  const [branding, setBranding] = useState(null)
  const [slots, setSlots] = useState([])
  const [service, setService] = useState(null)
  const [isLive, setIsLive] = useState(false)
  const [slotId, setSlotId] = useState('')
  const [question, setQuestion] = useState('')
  const [name, setName] = useState('')
  const [email, setEmail] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    fetch('/api/branding').then(r => r.json()).then(d => { if (d && !d.error) setBranding(d) })
    fetch('/api/bookings/slots').then(r => r.json()).then(d => { if (Array.isArray(d)) setSlots(d) })
  }, [])

  const svc = SERVICES.find(s => s.id === service)
  const totalPrice = svc ? svc.price + (isLive ? 22 : 0) : 0

  // Group slots by date
  const slotsByDate = slots.reduce((acc, s) => {
    if (!acc[s.date]) acc[s.date] = []
    acc[s.date].push(s)
    return acc
  }, {})

  const handleBook = async () => {
    if (!service) return toast.error('Please select a reading type.')
    if (!slotId) return toast.error('Please select a date and time.')
    if (!email) return toast.error('Please enter your email.')
    if (!question.trim()) return toast.error('Please enter your question or intention for the reading.')

    setBusy(true)
    try {
      const res = await fetch('/api/bookings/checkout', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ service_type: service, is_live: isLive, slot_id: slotId, question, customer_name: name, customer_email: email }),
      })
      const data = await res.json()
      if (data.url) {
        window.location.href = data.url
      } else {
        toast.error(data.error || 'Booking failed. Please try again.')
        setBusy(false)
      }
    } catch {
      toast.error('Booking failed. Please try again.')
      setBusy(false)
    }
  }

  const formatDate = (d) => new Date(d + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'long', month: 'long', day: 'numeric', year: 'numeric' })

  return (
    <div className="min-h-screen bg-black text-white">
      <SiteNavbar branding={branding} />

      {/* Hero */}
      <div className="relative py-20 px-4 text-center overflow-hidden border-b border-white/10">
        <div className="absolute inset-0 bg-gradient-to-b from-[#ff1177]/10 via-transparent to-transparent pointer-events-none"/>
        <Moon className="h-10 w-10 mx-auto text-[#ff1177] mb-4 animate-pulse"/>
        <h1 className="font-display text-5xl md:text-6xl mb-4">
          <span className="neon-pink">Tarot</span> Readings
        </h1>
        <p className="text-white/60 max-w-xl mx-auto text-lg">
          Recorded readings delivered to your inbox, or live sessions with full interaction. All readings come with a question submission.
        </p>
      </div>

      <div className="max-w-3xl mx-auto px-4 py-14 space-y-10">

        {/* Step 1 — Choose service */}
        <section>
          <div className="flex items-center gap-2 mb-5">
            <span className="w-7 h-7 rounded-full bg-[#ff1177] text-white text-xs flex items-center justify-center font-bold">1</span>
            <h2 className="font-display text-2xl">Choose Your Reading</h2>
          </div>
          <div className="grid gap-3">
            {SERVICES.map(s => (
              <button
                key={s.id}
                onClick={() => setService(s.id)}
                className={`glass rounded-xl p-5 text-left transition border-2 ${service === s.id ? 'border-[#ff1177] bg-[#ff1177]/5' : 'border-white/10 hover:border-white/30'}`}
              >
                <div className="flex justify-between items-start">
                  <div>
                    <p className="font-display text-lg">{s.label}</p>
                    <p className="text-white/50 text-sm flex items-center gap-1 mt-1"><Clock className="h-3 w-3"/>{s.duration}</p>
                    <p className="text-white/60 text-sm mt-2">{s.description}</p>
                  </div>
                  <div className="text-right ml-4 flex-shrink-0">
                    <p className="font-display text-2xl neon-pink">${s.price}</p>
                    <p className="text-white/40 text-xs">recorded</p>
                  </div>
                </div>
              </button>
            ))}
          </div>
        </section>

        {/* Step 2 — Live add-on */}
        {service && (
          <section>
            <div className="flex items-center gap-2 mb-5">
              <span className="w-7 h-7 rounded-full bg-[#ff1177] text-white text-xs flex items-center justify-center font-bold">2</span>
              <h2 className="font-display text-2xl">Delivery Format</h2>
            </div>
            <div className="grid sm:grid-cols-2 gap-3">
              <button
                onClick={() => setIsLive(false)}
                className={`glass rounded-xl p-5 text-left border-2 transition ${!isLive ? 'border-[#ff1177] bg-[#ff1177]/5' : 'border-white/10 hover:border-white/30'}`}
              >
                <p className="font-display text-lg">Recorded</p>
                <p className="text-white/50 text-sm mt-1">Reading recorded and emailed to you within 48 hours.</p>
                <p className="text-white/40 text-xs mt-2">Included in price</p>
              </button>
              <button
                onClick={() => setIsLive(true)}
                className={`glass rounded-xl p-5 text-left border-2 transition ${isLive ? 'border-[#3ea6ff] bg-[#3ea6ff]/5' : 'border-white/10 hover:border-white/30'}`}
              >
                <p className="font-display text-lg">Live Session</p>
                <p className="text-white/50 text-sm mt-1">Real-time reading with full interaction and follow-up questions.</p>
                <p className="neon-blue text-xs mt-2 font-medium">+$22</p>
              </button>
            </div>
          </section>
        )}

        {/* Step 3 — Pick a date */}
        {service && (
          <section>
            <div className="flex items-center gap-2 mb-5">
              <span className="w-7 h-7 rounded-full bg-[#ff1177] text-white text-xs flex items-center justify-center font-bold">3</span>
              <h2 className="font-display text-2xl">Select a Date & Time</h2>
            </div>
            {slots.length === 0 ? (
              <div className="glass rounded-xl p-8 text-center text-white/50">
                <Star className="h-8 w-8 mx-auto mb-3 opacity-30"/>
                <p>No available dates at the moment.</p>
                <p className="text-sm mt-1">Check back soon — new slots are added regularly.</p>
              </div>
            ) : (
              <div className="space-y-4">
                {Object.entries(slotsByDate).map(([date, dateSlots]) => (
                  <div key={date}>
                    <p className="text-white/50 text-xs uppercase tracking-widest mb-2">{formatDate(date)}</p>
                    <div className="flex flex-wrap gap-2">
                      {dateSlots.map(s => (
                        <button
                          key={s.id}
                          onClick={() => setSlotId(s.id)}
                          className={`px-4 py-2 rounded-lg text-sm border transition ${slotId === s.id ? 'border-[#ff1177] bg-[#ff1177]/10 text-white' : 'border-white/15 text-white/70 hover:border-white/40'}`}
                        >
                          {s.label || s.time}
                        </button>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
            )}
          </section>
        )}

        {/* Step 4 — Question + contact */}
        {service && slotId && (
          <section>
            <div className="flex items-center gap-2 mb-5">
              <span className="w-7 h-7 rounded-full bg-[#ff1177] text-white text-xs flex items-center justify-center font-bold">4</span>
              <h2 className="font-display text-2xl">Your Question & Details</h2>
            </div>
            <div className="glass rounded-xl p-6 space-y-4">
              <div>
                <Label className="text-white/70 mb-1 block">Your Question or Intention *</Label>
                <Textarea
                  rows={3}
                  value={question}
                  onChange={e => setQuestion(e.target.value)}
                  placeholder="What would you like guidance on? Be as specific as you'd like..."
                  className="bg-white/5 border-white/10"
                />
                <p className="text-xs text-white/40 mt-1">This shapes the reading. You can ask about love, career, spiritual path, a specific situation, or anything on your mind.</p>
              </div>
              <div className="grid sm:grid-cols-2 gap-4">
                <div>
                  <Label className="text-white/70 mb-1 block">Your Name</Label>
                  <Input value={name} onChange={e => setName(e.target.value)} placeholder="First name is fine" className="bg-white/5 border-white/10"/>
                </div>
                <div>
                  <Label className="text-white/70 mb-1 block">Email Address *</Label>
                  <Input type="email" value={email} onChange={e => setEmail(e.target.value)} placeholder="your@email.com" className="bg-white/5 border-white/10"/>
                  <p className="text-xs text-white/40 mt-1">Your recording or live link will be sent here.</p>
                </div>
              </div>
            </div>
          </section>
        )}

        {/* Order summary + book */}
        {service && slotId && (
          <section className="glass rounded-2xl p-6">
            <h3 className="font-display text-xl mb-4">Order Summary</h3>
            <div className="space-y-2 text-sm mb-4">
              <div className="flex justify-between">
                <span className="text-white/60">{svc?.label}</span>
                <span>${svc?.price}.00</span>
              </div>
              {isLive && (
                <div className="flex justify-between">
                  <span className="text-white/60">Live session add-on</span>
                  <span>$22.00</span>
                </div>
              )}
              {slotId && (
                <div className="flex justify-between text-white/50 text-xs">
                  <span>Date</span>
                  <span>{slots.find(s => s.id === slotId)?.date} at {slots.find(s => s.id === slotId)?.time}</span>
                </div>
              )}
            </div>
            <div className="border-t border-white/10 pt-3 flex justify-between font-display text-xl mb-5">
              <span>Total</span>
              <span className="neon-pink">${totalPrice}.00</span>
            </div>
            <Button
              onClick={handleBook}
              disabled={busy || !email || !question.trim()}
              className="w-full bg-gradient-to-r from-[#ff1177] to-[#3ea6ff] hover:opacity-90 text-white h-12 font-display text-lg glow-pink"
            >
              {busy ? <><Loader2 className="h-4 w-4 mr-2 animate-spin"/>Redirecting to payment...</> : <><Sparkles className="h-4 w-4 mr-2"/>Book & Pay — ${totalPrice}</>}
            </Button>
            <p className="text-xs text-white/40 text-center mt-3">Secure checkout via Stripe. Your question is private and only seen by your reader.</p>
          </section>
        )}

      </div>
      <SiteFooter branding={branding} />
    </div>
  )
}
