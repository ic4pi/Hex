'use client'
import { useEffect, useState } from 'react'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Switch } from '@/components/ui/switch'
import { Badge } from '@/components/ui/badge'
import { Plus, Trash2, CalendarDays } from 'lucide-react'
import { toast } from 'sonner'

function fmt(d) {
  if (!d) return ''
  return new Date(d + 'T12:00:00').toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric', year: 'numeric' })
}

export default function AdminSlotsPage() {
  const [slots, setSlots] = useState([])
  const [loading, setLoading] = useState(true)
  const [date, setDate] = useState('')
  const [time, setTime] = useState('')
  const [label, setLabel] = useState('')
  const [maxBookings, setMaxBookings] = useState(1)
  const [adding, setAdding] = useState(false)

  const load = () => {
    fetch('/api/admin/slots').then(r => r.json()).then(d => { setSlots(Array.isArray(d) ? d : []); setLoading(false) })
  }
  useEffect(() => { load() }, [])

  const add = async () => {
    if (!date || !time) return toast.error('Date and time are required.')
    setAdding(true)
    const res = await fetch('/api/admin/slots', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ date, time, label, max_bookings: maxBookings }),
    })
    if (res.ok) {
      toast.success('Slot added')
      setDate(''); setTime(''); setLabel(''); setMaxBookings(1)
      load()
    } else {
      toast.error('Failed to add slot')
    }
    setAdding(false)
  }

  const del = async (id) => {
    if (!confirm('Delete this slot?')) return
    const res = await fetch(`/api/admin/slots/${id}`, { method: 'DELETE' })
    if (res.ok) { toast.success('Deleted'); load() }
    else toast.error('Failed to delete')
  }

  const toggle = async (slot) => {
    const res = await fetch(`/api/admin/slots/${slot.id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ active: !slot.active }),
    })
    if (res.ok) load()
    else toast.error('Failed to update')
  }

  // Group by date
  const byDate = slots.reduce((acc, s) => {
    if (!acc[s.date]) acc[s.date] = []
    acc[s.date].push(s)
    return acc
  }, {})

  return (
    <div>
      <div className="mb-8">
        <p className="neon-pink uppercase tracking-widest text-xs">Availability</p>
        <h1 className="font-display text-4xl mt-2">Booking Slots</h1>
        <p className="text-white/50 mt-1 text-sm">Add the dates and times you're available for readings. These appear on the public booking page.</p>
      </div>

      {/* Add slot form */}
      <div className="glass rounded-xl p-6 mb-8">
        <h2 className="font-display text-xl mb-4">Add a New Slot</h2>
        <div className="grid sm:grid-cols-2 md:grid-cols-4 gap-4 mb-4">
          <div>
            <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Date *</label>
            <Input type="date" value={date} onChange={e => setDate(e.target.value)} className="bg-white/5 border-white/10"/>
          </div>
          <div>
            <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Time *</label>
            <Input type="time" value={time} onChange={e => setTime(e.target.value)} className="bg-white/5 border-white/10"/>
          </div>
          <div>
            <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Display Label</label>
            <Input value={label} onChange={e => setLabel(e.target.value)} placeholder="e.g. 2:00 PM EST" className="bg-white/5 border-white/10"/>
            <p className="text-xs text-white/30 mt-1">Leave blank to use time</p>
          </div>
          <div>
            <label className="text-xs text-white/50 uppercase tracking-widest block mb-1">Max Bookings</label>
            <Input type="number" min={1} value={maxBookings} onChange={e => setMaxBookings(parseInt(e.target.value) || 1)} className="bg-white/5 border-white/10"/>
          </div>
        </div>
        <Button onClick={add} disabled={adding || !date || !time} className="bg-[#ff1177] hover:bg-[#ff1177]/90 glow-pink">
          <Plus className="h-4 w-4 mr-2"/>{adding ? 'Adding...' : 'Add Slot'}
        </Button>
      </div>

      {/* Slots list */}
      {loading ? (
        <div className="text-white/50 text-center py-10">Loading slots...</div>
      ) : slots.length === 0 ? (
        <div className="glass rounded-xl p-12 text-center">
          <CalendarDays className="h-10 w-10 mx-auto text-white/20 mb-3"/>
          <p className="text-white/50">No slots yet. Add your first available date above.</p>
        </div>
      ) : (
        <div className="space-y-6">
          {Object.entries(byDate).sort(([a], [b]) => a.localeCompare(b)).map(([date, dateSlots]) => (
            <div key={date}>
              <p className="text-white/50 text-xs uppercase tracking-widest mb-3 flex items-center gap-2">
                <CalendarDays className="h-3 w-3"/>{fmt(date)}
              </p>
              <div className="glass rounded-xl overflow-hidden">
                {dateSlots.map((slot, i) => (
                  <div key={slot.id} className={`flex items-center gap-4 px-5 py-3 ${i > 0 ? 'border-t border-white/5' : ''}`}>
                    <div className="flex-1">
                      <span className="font-medium text-sm">{slot.label || slot.time}</span>
                      {slot.label && <span className="text-white/40 text-xs ml-2">({slot.time})</span>}
                    </div>
                    <div className="flex items-center gap-2">
                      <Badge className={slot.bookings_count >= slot.max_bookings ? 'bg-red-500/20 text-red-300 border-red-500/30 border' : 'bg-green-500/20 text-green-300 border-green-500/30 border'}>
                        {slot.bookings_count}/{slot.max_bookings} booked
                      </Badge>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-xs text-white/40">{slot.active ? 'Visible' : 'Hidden'}</span>
                      <Switch checked={slot.active} onCheckedChange={() => toggle(slot)}/>
                    </div>
                    <Button size="icon" variant="ghost" onClick={() => del(slot.id)} className="hover:text-red-400 h-8 w-8">
                      <Trash2 className="h-3 w-3"/>
                    </Button>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
