-- Hexpose! Supabase Schema
-- Run this entire file in your Supabase project's SQL Editor (https://app.supabase.com → SQL Editor)

-- ============ CATEGORIES ============
CREATE TABLE IF NOT EXISTS categories (
  id          TEXT PRIMARY KEY,
  slug        TEXT UNIQUE NOT NULL,
  name        TEXT NOT NULL,
  description TEXT DEFAULT '',
  created_at  TIMESTAMPTZ DEFAULT NOW()
);

-- ============ PRODUCTS ============
CREATE TABLE IF NOT EXISTS products (
  id               TEXT PRIMARY KEY,
  name             TEXT NOT NULL,
  slug             TEXT UNIQUE NOT NULL,
  category         TEXT DEFAULT '',
  description      TEXT DEFAULT '',
  rich_description TEXT DEFAULT '',
  price            NUMERIC(10,2) DEFAULT 0,
  compare_at_price NUMERIC(10,2) DEFAULT 0,
  sku              TEXT DEFAULT '',
  inventory        INTEGER DEFAULT 0,
  hero_image       TEXT DEFAULT '',
  gallery_images   JSONB DEFAULT '[]',
  featured         BOOLEAN DEFAULT FALSE,
  bestseller       BOOLEAN DEFAULT FALSE,
  new_arrival      BOOLEAN DEFAULT FALSE,
  limited_edition  BOOLEAN DEFAULT FALSE,
  active           BOOLEAN DEFAULT TRUE,
  seo_title        TEXT DEFAULT '',
  seo_description  TEXT DEFAULT '',
  spell                JSONB,
  merchize_product_id  TEXT DEFAULT '',
  merchize_sku         TEXT DEFAULT '',
  created_at           TIMESTAMPTZ DEFAULT NOW(),
  updated_at           TIMESTAMPTZ DEFAULT NOW()
);

-- ============ HERO SECTIONS ============
CREATE TABLE IF NOT EXISTS hero_sections (
  id               TEXT PRIMARY KEY,
  headline         TEXT DEFAULT '',
  subheadline      TEXT DEFAULT '',
  promo_text       TEXT DEFAULT '',
  primary_cta      JSONB DEFAULT '{}',
  secondary_cta    JSONB DEFAULT '{}',
  background_image TEXT DEFAULT '',
  overlay_image    TEXT DEFAULT '',
  countdown_to     TEXT DEFAULT '',
  promo_badge      TEXT DEFAULT '',
  glow_color       TEXT DEFAULT '#ff1177',
  updated_at       TIMESTAMPTZ DEFAULT NOW()
);

-- ============ BRANDING SETTINGS ============
CREATE TABLE IF NOT EXISTS branding_settings (
  id                   TEXT PRIMARY KEY,
  site_name            TEXT DEFAULT '',
  logo                 TEXT DEFAULT '',
  wordmark             TEXT DEFAULT '',
  tagline              TEXT DEFAULT '',
  favicon              TEXT DEFAULT '',
  theme_colors         JSONB DEFAULT '{}',
  button_style         TEXT DEFAULT 'glow',
  typography           JSONB DEFAULT '{}',
  footer_text          TEXT DEFAULT '',
  announcement_banner  TEXT DEFAULT '',
  social               JSONB DEFAULT '{}',
  updated_at           TIMESTAMPTZ DEFAULT NOW()
);

-- ============ SETTINGS (seed marker etc.) ============
CREATE TABLE IF NOT EXISTS settings (
  id         TEXT PRIMARY KEY,
  seeded_at  TIMESTAMPTZ,
  data       JSONB DEFAULT '{}'
);

-- ============ NEWSLETTER ============
CREATE TABLE IF NOT EXISTS newsletter (
  id         TEXT PRIMARY KEY,
  email      TEXT UNIQUE NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============ CONTACT MESSAGES ============
CREATE TABLE IF NOT EXISTS contact_messages (
  id         TEXT PRIMARY KEY,
  name       TEXT DEFAULT '',
  email      TEXT NOT NULL,
  subject    TEXT DEFAULT '',
  message    TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT NOW()
);

-- ============ ORDERS ============
CREATE TABLE IF NOT EXISTS orders (
  id                 TEXT PRIMARY KEY,
  stripe_session     TEXT UNIQUE,
  customer_email     TEXT DEFAULT '',
  customer_name      TEXT DEFAULT '',
  items              JSONB DEFAULT '[]',
  subtotal           NUMERIC(10,2) DEFAULT 0,
  total              NUMERIC(10,2) DEFAULT 0,
  status             TEXT DEFAULT 'paid',
  fulfillment_status TEXT DEFAULT '',
  tracking_number    TEXT DEFAULT '',
  tracking_carrier   TEXT DEFAULT '',
  updated_at         TIMESTAMPTZ DEFAULT NOW(),
  created_at         TIMESTAMPTZ DEFAULT NOW()
);

-- ============ BOOKING SLOTS (admin-created available dates) ============
CREATE TABLE IF NOT EXISTS booking_slots (
  id             TEXT PRIMARY KEY,
  date           TEXT NOT NULL,        -- e.g. "2026-07-30"
  time           TEXT NOT NULL,        -- e.g. "2:00 PM"
  label          TEXT DEFAULT '',      -- optional display label
  max_bookings   INTEGER DEFAULT 1,
  bookings_count INTEGER DEFAULT 0,
  active         BOOLEAN DEFAULT TRUE,
  created_at     TIMESTAMPTZ DEFAULT NOW()
);

-- ============ BOOKINGS ============
CREATE TABLE IF NOT EXISTS bookings (
  id             TEXT PRIMARY KEY,
  stripe_session TEXT UNIQUE,
  service_type   TEXT NOT NULL,        -- 'short' | 'full' | 'full-tea'
  is_live        BOOLEAN DEFAULT FALSE,
  price          NUMERIC(10,2) DEFAULT 0,
  question       TEXT DEFAULT '',
  customer_name  TEXT DEFAULT '',
  customer_email TEXT NOT NULL,
  slot_id        TEXT REFERENCES booking_slots(id),
  slot_date      TEXT DEFAULT '',
  slot_time      TEXT DEFAULT '',
  status         TEXT DEFAULT 'pending', -- pending | paid | completed | cancelled
  live_link      TEXT DEFAULT '',      -- admin fills in for live readings
  recording_url  TEXT DEFAULT '',      -- admin fills in when recording is ready
  notes          TEXT DEFAULT '',      -- admin notes
  created_at     TIMESTAMPTZ DEFAULT NOW(),
  updated_at     TIMESTAMPTZ DEFAULT NOW()
);

-- ============ ROW LEVEL SECURITY ============
-- We use the service_role key server-side, which bypasses RLS.
-- Disable RLS on all tables so the API works correctly.
ALTER TABLE categories        DISABLE ROW LEVEL SECURITY;
ALTER TABLE products          DISABLE ROW LEVEL SECURITY;
ALTER TABLE hero_sections     DISABLE ROW LEVEL SECURITY;
ALTER TABLE branding_settings DISABLE ROW LEVEL SECURITY;
ALTER TABLE settings          DISABLE ROW LEVEL SECURITY;
ALTER TABLE newsletter        DISABLE ROW LEVEL SECURITY;
ALTER TABLE contact_messages  DISABLE ROW LEVEL SECURITY;
ALTER TABLE orders            DISABLE ROW LEVEL SECURITY;
ALTER TABLE booking_slots     DISABLE ROW LEVEL SECURITY;
ALTER TABLE bookings          DISABLE ROW LEVEL SECURITY;
