'use client'
import { useEffect, useState } from 'react'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Textarea } from '@/components/ui/textarea'
import { Search, Moon, Video, Mail, Check } from 'lucide-react'
import { toast } from 'sonner'

const SERVICE_LABELS = { short: 'Short (15 min)', full: 'Full (45 min)', 'full-tea': 'Full + Tea Leaves' }

function fmt(d) {
  if (!d) return '—'
  return new Date(d).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })
}

function StatusBadge({ status }) {
  const styles = {
    paid:      'bg-green-500/20 text-green-300 border-green-500/30',
    pending:   'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
    completed: 'bg-purple-500/20 text-purple-300 border-purple-500/30',
    cancelled: 'bg-white/10 text-white/50 border-white/20',
  }
  return <Badge className={`border ${styles[status] || 'bg-white/10 text-white/50'}`}>{status}</Badge>
}

function BookingRow({ booking, onUpdate }) {
  const [liveLink, setLiveLink] = useState(booking.live_link || '')
  const [recordingUrl, setRecordingUrl] = useState(booking.recording_url || '')
  const [notes, setNotes] = useState(booking.notes || '')
  const [open, setOpen] = useState(false)
  const [saving, setSaving] = useState(false)

  const save = async (extra = {}) => {
    setSaving(true)
    const res = await fetch(`/api/admin/bookings/${booking.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ live_link: liveLink, recording_url: recordingUrl, notes, ...extra }),
    })
    if (res.ok) { toast.success('Saved'); onUpdate() }
    else toast.error('Failed to save')
    setSaving(false)
  }

  return (
    <div className="border-b border-white/5">
      <button className="w-full grid grid-cols-1 md:grid-cols-12 items-start gap-3 px-5 py-4 text-left text-sm hover:bg-white/2" onClick={() => setOpen(o => !o)}>
        <div className="col-span-3">
          <p className="font-medium">{booking.customer_name || '—'}</p>
          <p className="text-white/50 text-xs">{booking.customer_email}</p>
        </div>
        <div className="col-span-2 text-white/60 text-xs">{booking.slot_date} {booking.slot_time}</div>
        <div className="col-span-3">
          <p>{SERVICE_LABELS[booking.service_type] || booking.service_type}</p>
          {booking.is_live && <span className="text-xs text-[#3ea6ff]">+ Live</span>}
        </div>
        <div className="col-span-1 text-right font-medium">${booking.price?.toFixed(2)}</div>
        <div className="col-span-1 text-right"><StatusBadge status={booking.status}/></div>
        <div className="col-span-2 text-right text-white/40 text-xs">{fmt(booking.created_at)}</div>
      </button>

      {open && (
        <div className="px-5 pb-5 space-y-4 bg-white/2 border-t border-white/5">
          {/* Question */}
          <div className="glass rounded-lg p-4 mt-3">
            <p className="text-xs text-white/40 uppercase tracking-widest mb-1">Customer's Question</p>
            <p className="text-white/80 text-sm italic">"{booking.question || 'No question provided'}"</p>
          </div>

          <div className="grid sm:grid-cols-2 gap-4">
            {/* Live link */}
            {booking.is_live && (
              <div>
                <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Live Session Link</label>
                <div className="flex gap-2">
                  <Input value={liveLink} onChange={e => setLiveLink(e.target.value)} placeholder="https://zoom.us/j/..." className="bg-white/5 border-white/10 text-sm"/>
                  <Button size="sm" variant="outline" className="border-white/15 flex-shrink-0" onClick={() => save()} disabled={saving}><Video className="h-3 w-3"/></Button>
                </div>
              </div>
            )}

            {/* Recording URL */}
            <div>
              <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Recording URL</label>
              <div className="flex gap-2">
                <Input value={recordingUrl} onChange={e => setRecordingUrl(e.target.value)} placeholder="https://drive.google.com/..." className="bg-white/5 border-white/10 text-sm"/>
                <Button size="sm" variant="outline" className="border-white/15 flex-shrink-0" onClick={() => save()} disabled={saving}><Mail className="h-3 w-3"/></Button>
              </div>
            </div>
          </div>

          {/* Notes */}
          <div>
            <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Private Notes</label>
            <Textarea value={notes} onChange={e => setNotes(e.target.value)} rows={2} className="bg-white/5 border-white/10 text-sm"/>
          </div>

          {/* Actions */}
          <div className="flex gap-2 flex-wrap">
            <Button size="sm" className="bg-[#ff1177] hover:bg-[#ff1177]/90 glow-pink" onClick={() => save()} disabled={saving}>
              {saving ? 'Saving...' : 'Save Changes'}
            </Button>
            {booking.status === 'paid' && (
              <Button size="sm" variant="outline" className="border-green-500/40 text-green-300 hover:bg-green-500/10" onClick={() => save({ status: 'completed' })} disabled={saving}>
                <Check className="h-3 w-3 mr-1"/>Mark Completed
              </Button>
            )}
            {booking.status !== 'cancelled' && (
              <Button size="sm" variant="outline" className="border-white/15 text-white/50 hover:text-red-400" onClick={() => save({ status: 'cancelled' })} disabled={saving}>
                Cancel Booking
              </Button>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

export default function AdminBookingsPage() {
  const [bookings, setBookings] = useState([])
  const [loading, setLoading] = useState(true)
  const [q, setQ] = useState('')

  const load = () => {
    fetch('/api/admin/bookings').then(r => r.json()).then(d => { setBookings(Array.isArray(d) ? d : []); setLoading(false) })
  }
  useEffect(() => { load() }, [])

  const filtered = q ? bookings.filter(b =>
    b.customer_email?.toLowerCase().includes(q.toLowerCase()) ||
    b.customer_name?.toLowerCase().includes(q.toLowerCase())
  ) : bookings

  const totalRevenue = bookings.filter(b => b.status !== 'cancelled').reduce((s, b) => s + (b.price || 0), 0)

  return (
    <div>
      <div className="mb-8">
        <p className="neon-pink uppercase tracking-widest text-xs">Mystic Services</p>
        <h1 className="font-display text-4xl mt-2">Tarot Bookings</h1>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mb-8">
        {[
          { label: 'Total', val: bookings.length },
          { label: 'Paid', val: bookings.filter(b => b.status === 'paid').length },
          { label: 'Completed', val: bookings.filter(b => b.status === 'completed').length },
          { label: 'Revenue', val: `$${totalRevenue.toFixed(0)}` },
        ].map(s => (
          <div key={s.label} className="glass rounded-xl p-4 text-center">
            <p className="font-display text-2xl">{s.val}</p>
            <p className="text-xs text-white/50 uppercase tracking-widest mt-1">{s.label}</p>
          </div>
        ))}
      </div>

      <div className="relative mb-5">
        <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-white/40"/>
        <Input value={q} onChange={e => setQ(e.target.value)} placeholder="Search by name or email..." className="pl-9 bg-white/5 border-white/10 max-w-md"/>
      </div>

      <div className="glass rounded-xl overflow-hidden">
        <div className="hidden md:grid grid-cols-12 text-xs uppercase tracking-widest text-white/50 px-5 py-3 border-b border-white/10">
          <div className="col-span-3">Customer</div>
          <div className="col-span-2">Date & Time</div>
          <div className="col-span-3">Service</div>
          <div className="col-span-1 text-right">Price</div>
          <div className="col-span-1 text-right">Status</div>
          <div className="col-span-2 text-right">Booked</div>
        </div>
        {loading ? (
          <div className="p-10 text-center text-white/50">Loading bookings...</div>
        ) : filtered.length === 0 ? (
          <div className="p-12 text-center">
            <Moon className="h-8 w-8 mx-auto text-white/20 mb-3"/>
            <p className="text-white/50">{bookings.length === 0 ? 'No bookings yet. They will appear here after customers book readings.' : 'No bookings match your search.'}</p>
          </div>
        ) : filtered.map(b => <BookingRow key={b.id} booking={b} onUpdate={load}/>)}
      </div>
    </div>
  )
}
