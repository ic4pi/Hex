'use client'
import { Suspense, useEffect, useState } from 'react'
import { useSearchParams } from 'next/navigation'
import Link from 'next/link'
import SiteNavbar from '@/components/site-navbar'
import SiteFooter from '@/components/site-footer'
import { Button } from '@/components/ui/button'
import { Sparkles, Moon, Mail } from 'lucide-react'

function SuccessContent() {
  const searchParams = useSearchParams()
  const sessionId = searchParams.get('session_id')
  return (
    <>
      <div className="flex justify-center mb-6">
        <div className="relative">
          <Moon className="h-20 w-20 text-[#ff1177]" />
          <Sparkles className="h-6 w-6 text-[#3ea6ff] absolute -top-1 -right-1 animate-pulse" />
        </div>
      </div>
      <h1 className="font-display text-4xl md:text-5xl mb-4">
        <span className="neon-pink">Your reading</span> is booked.
      </h1>
      <p className="text-white/70 text-lg mb-2">
        The cards are already aligning for you.
      </p>
      <div className="glass rounded-xl p-5 mb-8 text-left space-y-3">
        <div className="flex items-start gap-3">
          <Mail className="h-5 w-5 text-[#ff1177] mt-0.5 flex-shrink-0"/>
          <div>
            <p className="text-white/80 text-sm font-medium">Check your email</p>
            <p className="text-white/50 text-xs">A confirmation has been sent. For recorded readings, your video will arrive within 48 hours. For live sessions, you'll receive a link before your scheduled time.</p>
          </div>
        </div>
      </div>
      {sessionId && (
        <p className="text-xs text-white/30 mb-6 font-mono break-all">ref: {sessionId}</p>
      )}
      <div className="flex flex-col sm:flex-row gap-3 justify-center">
        <Button asChild className="bg-[#ff1177] hover:bg-[#ff1177]/90 glow-pink">
          <Link href="/readings">Book Another Reading</Link>
        </Button>
        <Button asChild variant="outline" className="border-white/20 hover:bg-white/10">
          <Link href="/">Back to Home</Link>
        </Button>
      </div>
    </>
  )
}

export default function ReadingsSuccessPage() {
  const [branding, setBranding] = useState(null)
  useEffect(() => {
    fetch('/api/branding').then(r => r.json()).then(d => { if (d && !d.error) setBranding(d) })
  }, [])
  return (
    <div className="min-h-screen bg-black text-white">
      <SiteNavbar branding={branding} />
      <div className="max-w-2xl mx-auto px-4 py-24 text-center">
        <div className="glass rounded-3xl p-12">
          <Suspense fallback={<p className="text-white/50">Loading...</p>}>
            <SuccessContent />
          </Suspense>
        </div>
      </div>
      <SiteFooter branding={branding} />
    </div>
  )
}
