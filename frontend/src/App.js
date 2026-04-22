import React, { useState, useEffect, useCallback } from 'react';
import './App.css';
import { Toaster, toast } from 'sonner';
import { motion } from 'framer-motion';
import {
  Copy, Check, ShieldCheck, Sparkles, Film, AudioLines,
  HardDrive, PlugZap, Activity, AlertTriangle, ExternalLink,
  RefreshCw, ChevronDown, Monitor, Zap, Star
} from 'lucide-react';

import { Button } from './components/ui/button';
import { Badge } from './components/ui/badge';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from './components/ui/card';
import { Separator } from './components/ui/separator';
import {
  Accordion,
  AccordionContent,
  AccordionItem,
  AccordionTrigger,
} from './components/ui/accordion';
import {
  Tabs,
  TabsContent,
  TabsList,
  TabsTrigger,
} from './components/ui/tabs';
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from './components/ui/table';
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from './components/ui/tooltip';
import { Skeleton } from './components/ui/skeleton';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL || '';
// Use /api/ prefix for manifest URL - required for deployed environments
// Stremio derives base URL from manifest location, so /api/stream/* and /api/catalog/* will auto-route
const MANIFEST_URL = `${BACKEND_URL}/api/manifest.json`;
const MANIFEST_URL_DIRECT = `${BACKEND_URL}/api/manifest.json`;

// Animation variants
const fadeInUp = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.5, ease: 'easeOut' } },
};

const staggerContainer = {
  hidden: { opacity: 0 },
  visible: {
    opacity: 1,
    transition: { staggerChildren: 0.1, delayChildren: 0.1 },
  },
};

function App() {
  const [copied, setCopied] = useState(false);
  const [health, setHealth] = useState(null);
  const [healthLoading, setHealthLoading] = useState(true);
  const [stats, setStats] = useState(null);

  const fetchHealth = useCallback(async () => {
    setHealthLoading(true);
    try {
      const res = await fetch(`${BACKEND_URL}/api/health`);
      const data = await res.json();
      setHealth(data);
    } catch (err) {
      setHealth({ status: 'error', services: {}, addon: {} });
    } finally {
      setHealthLoading(false);
    }
  }, []);

  const fetchStats = useCallback(async () => {
    try {
      const res = await fetch(`${BACKEND_URL}/api/stats`);
      const data = await res.json();
      setStats(data);
    } catch (err) {
      // silently fail
    }
  }, []);

  useEffect(() => {
    fetchHealth();
    fetchStats();
  }, [fetchHealth, fetchStats]);

  const handleCopy = async () => {
    try {
      if (navigator.clipboard && navigator.clipboard.writeText) {
        await navigator.clipboard.writeText(MANIFEST_URL);
      } else {
        // Fallback for environments without clipboard API
        const textArea = document.createElement('textarea');
        textArea.value = MANIFEST_URL;
        textArea.style.position = 'fixed';
        textArea.style.left = '-9999px';
        document.body.appendChild(textArea);
        textArea.focus();
        textArea.select();
        document.execCommand('copy');
        document.body.removeChild(textArea);
      }
      setCopied(true);
      toast.success('Manifest URL copied to clipboard!', {
        description: 'Paste it in Stremio → Add-ons → Addon Repository URL',
      });
      setTimeout(() => setCopied(false), 3000);
    } catch (err) {
      // Even if copy fails, show the URL for manual selection
      toast.error('Could not copy automatically. Please select and copy the URL manually.');
    }
  };

  const getStatusBadge = (status) => {
    const styles = {
      healthy: 'bg-emerald-500/15 text-emerald-200 border-emerald-500/25',
      degraded: 'bg-amber-500/15 text-amber-200 border-amber-500/25',
      down: 'bg-red-500/15 text-red-200 border-red-500/25',
      unknown: 'bg-gray-500/15 text-gray-300 border-gray-500/25',
      error: 'bg-red-500/15 text-red-200 border-red-500/25',
    };
    return styles[status] || styles.unknown;
  };

  const getStatusDot = (status) => {
    const colors = {
      healthy: 'bg-emerald-400',
      degraded: 'bg-amber-400',
      down: 'bg-red-400',
      unknown: 'bg-gray-400',
      error: 'bg-red-400',
    };
    return colors[status] || colors.unknown;
  };

  return (
    <TooltipProvider>
      <div className="min-h-screen bg-[var(--cinema-black)]">
        <Toaster
          theme="dark"
          position="top-right"
          toastOptions={{
            style: {
              background: '#0B0D12',
              border: '1px solid rgba(255,255,255,0.1)',
              color: '#f5f0e8',
            },
          }}
        />

        {/* ====== NAV ====== */}
        <nav className="sticky top-0 z-50 backdrop-blur supports-[backdrop-filter]:bg-[var(--cinema-black)]/80 border-b border-[var(--cinema-card-border)]">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 h-16 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-[var(--gold)] flex items-center justify-center">
                <Film className="w-4 h-4 text-[var(--cinema-black)]" />
              </div>
              <span className="font-semibold text-lg tracking-tight" style={{ fontFamily: 'Space Grotesk' }}>
                Atmos 4K Only
              </span>
            </div>
            <div className="flex items-center gap-3">
              {health && (
                <Badge
                  data-testid="nav-status-summary"
                  variant="outline"
                  className={`${getStatusBadge(health.status)} text-xs border`}
                >
                  <span className={`w-1.5 h-1.5 rounded-full ${getStatusDot(health.status)} pulse-dot mr-1.5`} />
                  {health.status === 'healthy' ? 'All Systems Go' : health.status === 'degraded' ? 'Degraded' : 'Issues Detected'}
                </Badge>
              )}
              <Tooltip>
                <TooltipTrigger asChild>
                  <Button
                    data-testid="nav-copy-manifest-button"
                    size="sm"
                    onClick={handleCopy}
                    className="bg-[var(--gold)] text-black hover:bg-[var(--gold-2)] transition-colors duration-200"
                  >
                    {copied ? <Check className="w-4 h-4 mr-1" /> : <Copy className="w-4 h-4 mr-1" />}
                    {copied ? 'Copied!' : 'Install'}
                  </Button>
                </TooltipTrigger>
                <TooltipContent>Copy manifest URL to install in Stremio</TooltipContent>
              </Tooltip>
            </div>
          </div>
        </nav>

        {/* ====== HERO ====== */}
        <section className="hero-bg relative">
          <div className="relative z-10 max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-20 sm:py-28 lg:py-36">
            <div className="noise-overlay" />
            <div className="vignette" />
            <div className="amber-glow absolute inset-0" />
            
            <motion.div
              className="relative z-20 grid grid-cols-1 lg:grid-cols-2 gap-12 items-center"
              variants={staggerContainer}
              initial="hidden"
              animate="visible"
            >
              {/* Left: Copy */}
              <motion.div variants={fadeInUp}>
                <Badge variant="outline" className="mb-6 bg-[var(--gold)]/10 text-[var(--gold)] border-[var(--gold)]/30 px-3 py-1">
                  <Sparkles className="w-3 h-3 mr-1.5" />
                  Stremio Add-on v1.0.0
                </Badge>
                <h1 className="text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight mb-6" style={{ fontFamily: 'Space Grotesk' }}>
                  <span className="text-[var(--gold)]">4K</span> Dolby <span className="text-[var(--gold)]">Atmos</span>
                  <br />
                  <span className="text-foreground/90">Streams Only</span>
                </h1>
                <p className="text-base md:text-lg text-muted-foreground leading-relaxed max-w-lg mb-8">
                  Premium quality filtering for Stremio. Only 2160p UHD streams with Dolby Atmos audio,
                  resolved through Real-Debrid for instant playback.
                </p>
                <div className="flex flex-col sm:flex-row gap-3">
                  <Button
                    data-testid="hero-copy-manifest-button"
                    size="lg"
                    onClick={handleCopy}
                    className="bg-[var(--gold)] text-black hover:bg-[var(--gold-2)] font-semibold transition-colors duration-200 px-8"
                  >
                    {copied ? <Check className="w-5 h-5 mr-2" /> : <Copy className="w-5 h-5 mr-2" />}
                    {copied ? 'Copied to Clipboard!' : 'Copy Manifest URL'}
                  </Button>
                  <Button
                    data-testid="hero-view-manifest-button"
                    variant="secondary"
                    size="lg"
                    asChild
                    className="bg-white/5 text-foreground hover:bg-white/10 border border-white/10 transition-colors duration-200"
                  >
                    <a href={MANIFEST_URL_DIRECT} target="_blank" rel="noopener noreferrer">
                      <ExternalLink className="w-4 h-4 mr-2" />
                      View Manifest
                    </a>
                  </Button>
                </div>
              </motion.div>

              {/* Right: Install Card */}
              <motion.div variants={fadeInUp}>
                <Card className="bg-white/5 border-white/10 shadow-[var(--shadow-elev-2)] backdrop-blur-sm">
                  <CardHeader className="pb-3">
                    <CardTitle className="text-sm text-muted-foreground uppercase tracking-widest">
                      Manifest URL
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    <div className="flex items-center gap-2 p-3 rounded-lg bg-black/40 border border-white/5">
                      <code
                        data-testid="hero-manifest-url"
                        className="mono text-sm text-[var(--gold)] flex-1 truncate select-all"
                      >
                        {MANIFEST_URL}
                      </code>
                      <Tooltip>
                        <TooltipTrigger asChild>
                          <Button
                            size="icon"
                            variant="ghost"
                            onClick={handleCopy}
                            className="h-8 w-8 hover:bg-white/10 flex-shrink-0"
                            aria-label="Copy manifest URL"
                          >
                            {copied ? <Check className="w-4 h-4 text-emerald-400" /> : <Copy className="w-4 h-4" />}
                          </Button>
                        </TooltipTrigger>
                        <TooltipContent>Copy to clipboard</TooltipContent>
                      </Tooltip>
                    </div>
                    <Separator className="my-4 bg-white/5" />
                    <div className="grid grid-cols-3 gap-4 text-center">
                      <div>
                        <div className="text-2xl font-bold text-[var(--gold)]" style={{ fontFamily: 'Space Grotesk' }}>4K</div>
                        <div className="text-xs text-muted-foreground">Resolution</div>
                      </div>
                      <div>
                        <div className="text-2xl font-bold text-[var(--gold)]" style={{ fontFamily: 'Space Grotesk' }}>Atmos</div>
                        <div className="text-xs text-muted-foreground">Audio</div>
                      </div>
                      <div>
                        <div className="text-2xl font-bold text-[var(--gold)]" style={{ fontFamily: 'Space Grotesk' }}>RD</div>
                        <div className="text-xs text-muted-foreground">Debrid</div>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            </motion.div>
          </div>
        </section>

        {/* ====== FEATURES ====== */}
        <section className="py-14 sm:py-18 lg:py-24 bg-[var(--cinema-black)]">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5 }}
              className="text-center mb-12"
            >
              <h2 className="text-xl sm:text-2xl font-semibold tracking-tight mb-3" style={{ fontFamily: 'Space Grotesk' }}>
                Premium Quality Filtering
              </h2>
              <p className="text-muted-foreground max-w-xl mx-auto">
                Every stream is verified for resolution, audio codec, and source quality before being returned to Stremio.
              </p>
            </motion.div>

            <motion.div
              className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 lg:gap-6"
              variants={staggerContainer}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
            >
              {/* 4K Card */}
              <motion.div variants={fadeInUp}>
                <div data-testid="feature-4k-card" className="cinema-card rounded-xl p-6 h-full">
                  <div className="w-10 h-10 rounded-lg bg-[var(--gold)]/15 flex items-center justify-center mb-4">
                    <Monitor className="w-5 h-5 text-[var(--gold)]" />
                  </div>
                  <h3 className="font-semibold text-lg mb-2" style={{ fontFamily: 'Space Grotesk' }}>4K Ultra HD Only</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    Only UHD streams returned. Matches 2160p, 4K, and UHD tags. No 1080p or lower resolution clutter in your results.
                  </p>
                </div>
              </motion.div>

              {/* Atmos Card */}
              <motion.div variants={fadeInUp}>
                <div data-testid="feature-atmos-card" className="cinema-card rounded-xl p-6 h-full">
                  <div className="w-10 h-10 rounded-lg bg-[var(--gold)]/15 flex items-center justify-center mb-4">
                    <AudioLines className="w-5 h-5 text-[var(--gold)]" />
                  </div>
                  <h3 className="font-semibold text-lg mb-2" style={{ fontFamily: 'Space Grotesk' }}>Dolby Atmos Audio</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    Atmos-only audio tracks prioritized. Supports TrueHD Atmos, DDP5.1 Atmos, DDP7.1 Atmos, and EAC3 Atmos variants.
                  </p>
                </div>
              </motion.div>

              {/* Real-Debrid Card */}
              <motion.div variants={fadeInUp}>
                <div data-testid="feature-real-debrid-card" className="cinema-card rounded-xl p-6 h-full">
                  <div className="w-10 h-10 rounded-lg bg-[var(--gold)]/15 flex items-center justify-center mb-4">
                    <PlugZap className="w-5 h-5 text-[var(--gold)]" />
                  </div>
                  <h3 className="font-semibold text-lg mb-2" style={{ fontFamily: 'Space Grotesk' }}>Real-Debrid Powered</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    Premium debrid sources for stable, fast playback. Cached results are instantly available with no wait time.
                  </p>
                </div>
              </motion.div>

              {/* Quality Scoring */}
              <motion.div variants={fadeInUp}>
                <div className="cinema-card rounded-xl p-6 h-full">
                  <div className="w-10 h-10 rounded-lg bg-[var(--gold)]/15 flex items-center justify-center mb-4">
                    <Star className="w-5 h-5 text-[var(--gold)]" />
                  </div>
                  <h3 className="font-semibold text-lg mb-2" style={{ fontFamily: 'Space Grotesk' }}>Smart Ranking</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    Results scored by REMUX, BluRay, WEB-DL, Dolby Vision, HDR, HEVC. Best quality always on top.
                  </p>
                </div>
              </motion.div>

              {/* Series Support */}
              <motion.div variants={fadeInUp}>
                <div className="cinema-card rounded-xl p-6 h-full">
                  <div className="w-10 h-10 rounded-lg bg-[var(--gold)]/15 flex items-center justify-center mb-4">
                    <Film className="w-5 h-5 text-[var(--gold)]" />
                  </div>
                  <h3 className="font-semibold text-lg mb-2" style={{ fontFamily: 'Space Grotesk' }}>Movies & Series</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    Full support for both movies and TV series. Episode-level matching ensures exact season and episode results.
                  </p>
                </div>
              </motion.div>

              {/* Caching */}
              <motion.div variants={fadeInUp}>
                <div className="cinema-card rounded-xl p-6 h-full">
                  <div className="w-10 h-10 rounded-lg bg-[var(--gold)]/15 flex items-center justify-center mb-4">
                    <Zap className="w-5 h-5 text-[var(--gold)]" />
                  </div>
                  <h3 className="font-semibold text-lg mb-2" style={{ fontFamily: 'Space Grotesk' }}>Smart Caching</h3>
                  <p className="text-sm text-muted-foreground leading-relaxed">
                    In-memory cache reduces duplicate lookups. Faster responses on repeated searches with 5-minute TTL.
                  </p>
                </div>
              </motion.div>
            </motion.div>
          </div>
        </section>

        {/* ====== INSTALLATION ====== */}
        <section className="py-14 sm:py-18 lg:py-24 bg-[var(--cinema-ink)]">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5 }}
              className="text-center mb-12"
            >
              <h2 className="text-xl sm:text-2xl font-semibold tracking-tight mb-3" style={{ fontFamily: 'Space Grotesk' }}>
                Install in Stremio
              </h2>
              <p data-testid="installation-instructions" className="text-muted-foreground max-w-xl mx-auto">
                Three simple steps to start streaming 4K Atmos content through Stremio.
              </p>
            </motion.div>

            <motion.div
              className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-12"
              variants={staggerContainer}
              initial="hidden"
              whileInView="visible"
              viewport={{ once: true }}
            >
              {/* Step 1 */}
              <motion.div variants={fadeInUp}>
                <Card data-testid="install-step-copy" className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)] h-full">
                  <CardContent className="pt-6">
                    <div className="flex items-start gap-4">
                      <div className="step-number">1</div>
                      <div>
                        <h3 className="font-semibold mb-2" style={{ fontFamily: 'Space Grotesk' }}>Copy Manifest URL</h3>
                        <p className="text-sm text-muted-foreground leading-relaxed">
                          Click the &quot;Copy Manifest URL&quot; button above, or copy it from the URL field in the hero section.
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              {/* Step 2 */}
              <motion.div variants={fadeInUp}>
                <Card data-testid="install-step-open-stremio" className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)] h-full">
                  <CardContent className="pt-6">
                    <div className="flex items-start gap-4">
                      <div className="step-number">2</div>
                      <div>
                        <h3 className="font-semibold mb-2" style={{ fontFamily: 'Space Grotesk' }}>Open Stremio Add-ons</h3>
                        <p className="text-sm text-muted-foreground leading-relaxed">
                          Open Stremio, go to Add-ons. Paste the URL into the &quot;Addon Repository URL&quot; field at the top.
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>

              {/* Step 3 */}
              <motion.div variants={fadeInUp}>
                <Card data-testid="install-step-install" className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)] h-full">
                  <CardContent className="pt-6">
                    <div className="flex items-start gap-4">
                      <div className="step-number">3</div>
                      <div>
                        <h3 className="font-semibold mb-2" style={{ fontFamily: 'Space Grotesk' }}>Install & Enjoy</h3>
                        <p className="text-sm text-muted-foreground leading-relaxed">
                          Confirm installation. Streams will be automatically filtered for 4K Dolby Atmos quality.
                        </p>
                      </div>
                    </div>
                  </CardContent>
                </Card>
              </motion.div>
            </motion.div>

            {/* FAQ */}
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: 0.2 }}
              className="max-w-2xl mx-auto"
            >
              <Accordion data-testid="installation-faq" type="single" collapsible className="w-full">
                <AccordionItem value="why-4k" className="border-[var(--cinema-card-border)]">
                  <AccordionTrigger className="text-foreground/90 hover:text-foreground hover:no-underline">
                    Why only 4K?
                  </AccordionTrigger>
                  <AccordionContent className="text-muted-foreground">
                    This add-on is designed for users with 4K displays and sound systems who want only the highest quality streams.
                    By filtering out all non-4K content, you get a clean, focused selection of premium streams every time.
                  </AccordionContent>
                </AccordionItem>
                <AccordionItem value="why-rd" className="border-[var(--cinema-card-border)]">
                  <AccordionTrigger className="text-foreground/90 hover:text-foreground hover:no-underline">
                    Why is Real-Debrid required?
                  </AccordionTrigger>
                  <AccordionContent className="text-muted-foreground">
                    Real-Debrid provides fast, cached download links from torrent sources. Without it, streams would rely on
                    peer-to-peer connections which are often slow and unreliable for large 4K files. Real-Debrid ensures
                    stable, high-speed streaming.
                  </AccordionContent>
                </AccordionItem>
                <AccordionItem value="no-atmos" className="border-[var(--cinema-card-border)]">
                  <AccordionTrigger className="text-foreground/90 hover:text-foreground hover:no-underline">
                    What if no Atmos streams exist for a title?
                  </AccordionTrigger>
                  <AccordionContent className="text-muted-foreground">
                    If no streams match both 4K resolution and Dolby Atmos audio, the add-on will return an empty result.
                    This is by design &mdash; the add-on strictly filters for both requirements rather than compromising on quality.
                  </AccordionContent>
                </AccordionItem>
              </Accordion>
            </motion.div>
          </div>
        </section>

        {/* ====== STATUS / HEALTH ====== */}
        <section className="py-14 sm:py-18 lg:py-24 bg-[var(--cinema-black)]">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5 }}
              className="flex items-center justify-between mb-8"
            >
              <div>
                <h2 className="text-xl sm:text-2xl font-semibold tracking-tight" style={{ fontFamily: 'Space Grotesk' }}>
                  Service Status
                </h2>
                <p className="text-sm text-muted-foreground mt-1">Real-time health of connected services</p>
              </div>
              <Button
                data-testid="status-refresh-button"
                variant="ghost"
                size="sm"
                onClick={() => { fetchHealth(); fetchStats(); toast.info('Refreshing status...'); }}
                className="hover:bg-white/5 transition-colors duration-200"
                disabled={healthLoading}
              >
                <RefreshCw className={`w-4 h-4 mr-2 ${healthLoading ? 'animate-spin' : ''}`} />
                Refresh
              </Button>
            </motion.div>

            <div data-testid="status-panel" className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Overall Status */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: 0.1 }}
              >
                <Card className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)] h-full">
                  <CardHeader>
                    <CardTitle className="text-base" style={{ fontFamily: 'Space Grotesk' }}>
                      <Activity className="w-4 h-4 inline mr-2 text-[var(--gold)]" />
                      Overall Status
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {healthLoading ? (
                      <div className="space-y-3">
                        <Skeleton className="h-8 w-32 bg-white/5" />
                        <Skeleton className="h-4 w-48 bg-white/5" />
                        <Skeleton className="h-4 w-40 bg-white/5" />
                      </div>
                    ) : health ? (
                      <div className="space-y-4">
                        <div className="flex items-center gap-3">
                          <Badge
                            variant="outline"
                            className={`${getStatusBadge(health.status)} text-sm border px-3 py-1`}
                          >
                            <span className={`w-2 h-2 rounded-full ${getStatusDot(health.status)} pulse-dot mr-2`} />
                            {health.status === 'healthy' ? 'All Systems Operational' : health.status === 'degraded' ? 'Partially Degraded' : 'Issues Detected'}
                          </Badge>
                        </div>
                        {health.addon && (
                          <div className="text-sm text-muted-foreground space-y-1">
                            <p>Add-on: <span className="text-foreground/80">{health.addon.name} v{health.addon.version}</span></p>
                            <p>ID: <code className="mono text-xs text-[var(--gold)]/70">{health.addon.id}</code></p>
                          </div>
                        )}
                        {health.cache && (
                          <p className="text-sm text-muted-foreground">
                            Cache entries: <span className="text-foreground/80">{health.cache.entries}</span>
                          </p>
                        )}
                        {stats && (
                          <p className="text-sm text-muted-foreground">
                            Total requests: <span className="text-foreground/80">{stats.total_requests}</span>
                          </p>
                        )}
                      </div>
                    ) : (
                      <p className="text-muted-foreground text-sm">Unable to fetch status</p>
                    )}
                  </CardContent>
                </Card>
              </motion.div>

              {/* Service Details */}
              <motion.div
                initial={{ opacity: 0, y: 20 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true }}
                transition={{ duration: 0.5, delay: 0.2 }}
              >
                <Card className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)] h-full">
                  <CardHeader>
                    <CardTitle className="text-base" style={{ fontFamily: 'Space Grotesk' }}>
                      <ShieldCheck className="w-4 h-4 inline mr-2 text-[var(--gold)]" />
                      Service Details
                    </CardTitle>
                  </CardHeader>
                  <CardContent>
                    {healthLoading ? (
                      <div className="space-y-4">
                        <Skeleton className="h-12 w-full bg-white/5" />
                        <Skeleton className="h-12 w-full bg-white/5" />
                      </div>
                    ) : health?.services ? (
                      <div className="space-y-4">
                        {/* Real-Debrid */}
                        <div data-testid="status-real-debrid" className="flex items-start justify-between p-3 rounded-lg bg-black/30 border border-white/5">
                          <div className="flex items-center gap-3">
                            <PlugZap className="w-4 h-4 text-[var(--gold)] flex-shrink-0 mt-0.5" />
                            <div>
                              <p className="text-sm font-medium">Real-Debrid</p>
                              <p className="text-xs text-muted-foreground mt-0.5">
                                {health.services.realdebrid?.details || 'No details'}
                              </p>
                            </div>
                          </div>
                          <Badge
                            variant="outline"
                            className={`${getStatusBadge(health.services.realdebrid?.status)} text-xs border flex-shrink-0`}
                          >
                            <span className={`w-1.5 h-1.5 rounded-full ${getStatusDot(health.services.realdebrid?.status)} mr-1.5`} />
                            {health.services.realdebrid?.status || 'unknown'}
                          </Badge>
                        </div>

                        {/* Comet */}
                        <div data-testid="status-comet" className="flex items-start justify-between p-3 rounded-lg bg-black/30 border border-white/5">
                          <div className="flex items-center gap-3">
                            <HardDrive className="w-4 h-4 text-[var(--gold)] flex-shrink-0 mt-0.5" />
                            <div>
                              <p className="text-sm font-medium">Comet</p>
                              <p className="text-xs text-muted-foreground mt-0.5">
                                {health.services.comet?.details || 'No details'}
                              </p>
                            </div>
                          </div>
                          <Badge
                            variant="outline"
                            className={`${getStatusBadge(health.services.comet?.status)} text-xs border flex-shrink-0`}
                          >
                            <span className={`w-1.5 h-1.5 rounded-full ${getStatusDot(health.services.comet?.status)} mr-1.5`} />
                            {health.services.comet?.status || 'unknown'}
                          </Badge>
                        </div>

                        <p data-testid="status-last-checked" className="text-xs text-muted-foreground text-right">
                          Last checked: {new Date().toLocaleTimeString()}
                        </p>
                      </div>
                    ) : (
                      <p className="text-muted-foreground text-sm">Unable to fetch service details</p>
                    )}
                  </CardContent>
                </Card>
              </motion.div>
            </div>
          </div>
        </section>

        {/* ====== CONFIGURATION ====== */}
        <section className="py-14 sm:py-18 lg:py-24 bg-[var(--cinema-ink)]">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5 }}
              className="mb-8"
            >
              <h2 className="text-xl sm:text-2xl font-semibold tracking-tight mb-3" style={{ fontFamily: 'Space Grotesk' }}>
                Configuration
              </h2>
              <p className="text-muted-foreground">
                Environment variables needed for self-hosting this add-on.
              </p>
            </motion.div>

            <motion.div
              initial={{ opacity: 0, y: 20 }}
              whileInView={{ opacity: 1, y: 0 }}
              viewport={{ once: true }}
              transition={{ duration: 0.5, delay: 0.1 }}
            >
              {/* Security Alert */}
              <div data-testid="config-security-alert" className="flex items-start gap-3 p-4 rounded-lg bg-amber-500/5 border border-amber-500/15 mb-6">
                <AlertTriangle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
                <p className="text-sm text-amber-200/80">
                  Never paste tokens into public screenshots. This page lists variables only; it does not store secrets.
                </p>
              </div>

              <Tabs defaultValue="required" className="w-full">
                <TabsList className="bg-[var(--cinema-card)] border border-[var(--cinema-card-border)] mb-4">
                  <TabsTrigger data-testid="config-tab-required" value="required" className="data-[state=active]:bg-[var(--gold)] data-[state=active]:text-black">
                    Required
                  </TabsTrigger>
                  <TabsTrigger data-testid="config-tab-optional" value="optional" className="data-[state=active]:bg-[var(--gold)] data-[state=active]:text-black">
                    Optional
                  </TabsTrigger>
                </TabsList>

                <TabsContent value="required">
                  <Card className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)]">
                    <CardContent className="pt-6">
                      <Table>
                        <TableHeader>
                          <TableRow className="border-[var(--cinema-card-border)] hover:bg-transparent">
                            <TableHead className="text-muted-foreground">Variable</TableHead>
                            <TableHead className="text-muted-foreground">Description</TableHead>
                            <TableHead className="text-muted-foreground">Example</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          <TableRow data-testid="env-real-debrid-api-token" className="border-[var(--cinema-card-border)]">
                            <TableCell>
                              <code className="mono text-sm text-[var(--gold)]">REAL_DEBRID_TOKEN</code>
                            </TableCell>
                            <TableCell className="text-sm text-muted-foreground">
                              Real-Debrid API token for resolving premium links.
                            </TableCell>
                            <TableCell>
                              <code className="mono text-xs text-foreground/60">&lt;your_token&gt;</code>
                            </TableCell>
                          </TableRow>
                          <TableRow data-testid="env-mongo-uri" className="border-[var(--cinema-card-border)]">
                            <TableCell>
                              <code className="mono text-sm text-[var(--gold)]">MONGO_URL</code>
                            </TableCell>
                            <TableCell className="text-sm text-muted-foreground">
                              MongoDB connection string for caching and telemetry.
                            </TableCell>
                            <TableCell>
                              <code className="mono text-xs text-foreground/60">mongodb://localhost:27017</code>
                            </TableCell>
                          </TableRow>
                        </TableBody>
                      </Table>
                    </CardContent>
                  </Card>
                </TabsContent>

                <TabsContent value="optional">
                  <Card className="bg-[var(--cinema-card)] border-[var(--cinema-card-border)]">
                    <CardContent className="pt-6">
                      <Table>
                        <TableHeader>
                          <TableRow className="border-[var(--cinema-card-border)] hover:bg-transparent">
                            <TableHead className="text-muted-foreground">Variable</TableHead>
                            <TableHead className="text-muted-foreground">Description</TableHead>
                            <TableHead className="text-muted-foreground">Default</TableHead>
                          </TableRow>
                        </TableHeader>
                        <TableBody>
                          <TableRow data-testid="env-log-level" className="border-[var(--cinema-card-border)]">
                            <TableCell>
                              <code className="mono text-sm text-[var(--gold)]">DB_NAME</code>
                            </TableCell>
                            <TableCell className="text-sm text-muted-foreground">
                              Database name for MongoDB.
                            </TableCell>
                            <TableCell>
                              <code className="mono text-xs text-foreground/60">atmos4k_db</code>
                            </TableCell>
                          </TableRow>
                          <TableRow className="border-[var(--cinema-card-border)]">
                            <TableCell>
                              <code className="mono text-sm text-[var(--gold)]">CORS_ORIGINS</code>
                            </TableCell>
                            <TableCell className="text-sm text-muted-foreground">
                              Allowed CORS origins.
                            </TableCell>
                            <TableCell>
                              <code className="mono text-xs text-foreground/60">*</code>
                            </TableCell>
                          </TableRow>
                        </TableBody>
                      </Table>
                    </CardContent>
                  </Card>
                </TabsContent>
              </Tabs>
            </motion.div>
          </div>
        </section>

        {/* ====== FOOTER ====== */}
        <footer className="py-8 bg-[var(--cinema-black)] border-t border-[var(--cinema-card-border)]">
          <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex flex-col sm:flex-row items-center justify-between gap-4">
              <div className="flex items-center gap-2">
                <div className="w-6 h-6 rounded bg-[var(--gold)] flex items-center justify-center">
                  <Film className="w-3 h-3 text-[var(--cinema-black)]" />
                </div>
                <span className="text-sm text-muted-foreground">Atmos 4K Only v1.0.0</span>
              </div>
              <div className="flex items-center gap-4 text-xs text-muted-foreground">
                <a
                  href={MANIFEST_URL_DIRECT}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-foreground/80 transition-colors duration-200"
                >
                  Manifest
                </a>
                <a
                  href={`${BACKEND_URL}/api/health`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-foreground/80 transition-colors duration-200"
                >
                  Health
                </a>
                <a
                  href={`${BACKEND_URL}/api/configure`}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="hover:text-foreground/80 transition-colors duration-200"
                >
                  Configure
                </a>
                <span>Built with Emergent</span>
              </div>
            </div>
          </div>
        </footer>
      </div>
    </TooltipProvider>
  );
}

export default App;
