{
  "project": {
    "name": "Atmos 4K Only",
    "type": "single-page landing + configure",
    "brand_attributes": [
      "cinematic",
      "premium",
      "trustworthy",
      "technical-but-friendly",
      "minimal clutter",
      "high-contrast"
    ],
    "primary_success_actions": [
      "User copies manifest URL",
      "User understands install steps",
      "User verifies Real-Debrid/Torrentio health",
      "User sees required env vars and config expectations"
    ]
  },

  "visual_personality": {
    "mood": "Movie-theater dark with warm metallic highlights (no loud neon).",
    "style_fusion": [
      "Streaming-service hero (immersive, cinematic)",
      "Swiss-style clarity for instructions (tight hierarchy, clean spacing)",
      "Bento grid for features/status cards",
      "Subtle film-grain texture + soft amber glow accents"
    ],
    "background_treatment": {
      "rule": "Dark solids dominate; gradients only as subtle section overlays and never exceed 20% viewport.",
      "recommended": [
        "Radial amber glow behind hero title (very subtle)",
        "Noise overlay (CSS) to avoid flat blacks",
        "Vignette edges for cinematic depth"
      ]
    }
  },

  "typography": {
    "font_pairing": {
      "display": {
        "family": "Space Grotesk",
        "fallback": "ui-sans-serif, system-ui",
        "usage": "Hero title, section headings, key numbers",
        "weights": [600, 700]
      },
      "body": {
        "family": "Inter",
        "fallback": "ui-sans-serif, system-ui",
        "usage": "Body copy, instructions, labels",
        "weights": [400, 500, 600]
      },
      "mono": {
        "family": "IBM Plex Mono",
        "fallback": "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace",
        "usage": "Manifest URL, env vars, code blocks",
        "weights": [400, 500]
      }
    },
    "tailwind_text_hierarchy": {
      "h1": "text-4xl sm:text-5xl lg:text-6xl font-semibold tracking-tight",
      "h2": "text-base md:text-lg font-medium text-muted-foreground",
      "section_title": "text-xl sm:text-2xl font-semibold tracking-tight",
      "body": "text-sm sm:text-base leading-relaxed text-foreground/85",
      "small": "text-xs text-muted-foreground"
    },
    "copy_rules": [
      "Keep hero subtitle to 1–2 lines.",
      "Use short, technical microcopy (e.g., “Manifest URL”, “Health”, “Required env vars”).",
      "Prefer sentence case; avoid ALL CAPS except tiny badges." 
    ]
  },

  "color_system": {
    "notes": [
      "Dark theme required.",
      "Gold/amber accents for premium feel.",
      "Avoid saturated gradients; keep accents warm and controlled.",
      "Use off-white (not pure white) for long reading comfort."
    ],
    "css_custom_properties": {
      "how_to_apply": "Update /app/frontend/src/index.css tokens under .dark and :root. Default app should run in dark mode by adding class 'dark' on html/body/root.",
      "tokens": {
        "--background": "220 14% 4%",
        "--foreground": "40 20% 96%",

        "--card": "220 14% 6%",
        "--card-foreground": "40 20% 96%",

        "--popover": "220 14% 6%",
        "--popover-foreground": "40 20% 96%",

        "--primary": "42 92% 55%",
        "--primary-foreground": "220 14% 6%",

        "--secondary": "220 10% 12%",
        "--secondary-foreground": "40 20% 96%",

        "--muted": "220 10% 10%",
        "--muted-foreground": "40 10% 70%",

        "--accent": "42 70% 18%",
        "--accent-foreground": "40 20% 96%",

        "--destructive": "0 70% 45%",
        "--destructive-foreground": "40 20% 96%",

        "--border": "220 10% 16%",
        "--input": "220 10% 16%",
        "--ring": "42 92% 55%",

        "--radius": "0.75rem",

        "--chart-1": "42 92% 55%",
        "--chart-2": "190 70% 45%",
        "--chart-3": "160 55% 40%",
        "--chart-4": "0 70% 55%",
        "--chart-5": "260 60% 60%"
      },
      "extended_tokens_add_to_index_css": {
        "--cinema-black": "#07080A",
        "--cinema-ink": "#0B0D12",
        "--cinema-card": "rgba(255,255,255,0.04)",
        "--cinema-card-border": "rgba(255,255,255,0.08)",
        "--gold": "#F5C451",
        "--gold-2": "#D9A441",
        "--amber-glow": "rgba(245,196,81,0.18)",
        "--focus": "rgba(245,196,81,0.45)",
        "--shadow-elev-1": "0 10px 30px rgba(0,0,0,0.55)",
        "--shadow-elev-2": "0 18px 60px rgba(0,0,0,0.65)",
        "--noise-opacity": "0.06"
      }
    },
    "allowed_gradients": {
      "rule": "Gradients only as subtle background overlays; never on small elements; never on text-heavy areas; never exceed 20% viewport.",
      "examples": [
        "radial-gradient(600px circle at 20% 10%, rgba(245,196,81,0.14), transparent 55%)",
        "radial-gradient(700px circle at 80% 0%, rgba(56,189,248,0.08), transparent 60%)"
      ]
    }
  },

  "layout_and_grid": {
    "page_structure": [
      "Sticky top nav (minimal)",
      "Hero (title + subtitle + manifest URL + copy button)",
      "Features (bento grid)",
      "Installation (stepper-like cards)",
      "Status/Health (badges + last checked + details)",
      "Configuration (env vars table + notes)",
      "Footer (tiny, muted)"
    ],
    "container": {
      "max_width": "max-w-6xl",
      "padding": "px-4 sm:px-6 lg:px-8",
      "section_spacing": "py-14 sm:py-18 lg:py-24",
      "grid": "Use 12-col mental model; implement with Tailwind grid-cols-1 sm:grid-cols-2 lg:grid-cols-12 and span utilities."
    },
    "hero_layout": {
      "pattern": "Split-screen on lg: left copy, right ‘Install card’. On mobile: stacked with install card first after title.",
      "hero_backdrop": [
        "Full-bleed background image with heavy dark overlay",
        "Vignette + noise",
        "Subtle amber glow behind logotype"
      ]
    }
  },

  "components": {
    "component_path": {
      "shadcn_ui": {
        "button": "/app/frontend/src/components/ui/button.jsx",
        "badge": "/app/frontend/src/components/ui/badge.jsx",
        "card": "/app/frontend/src/components/ui/card.jsx",
        "separator": "/app/frontend/src/components/ui/separator.jsx",
        "tabs": "/app/frontend/src/components/ui/tabs.jsx",
        "table": "/app/frontend/src/components/ui/table.jsx",
        "tooltip": "/app/frontend/src/components/ui/tooltip.jsx",
        "accordion": "/app/frontend/src/components/ui/accordion.jsx",
        "alert": "/app/frontend/src/components/ui/alert.jsx",
        "sonner_toast": "/app/frontend/src/components/ui/sonner.jsx",
        "skeleton": "/app/frontend/src/components/ui/skeleton.jsx",
        "progress": "/app/frontend/src/components/ui/progress.jsx"
      },
      "icons": {
        "library": "lucide-react",
        "recommended": [
          "Copy",
          "Check",
          "ShieldCheck",
          "Sparkles",
          "Film",
          "AudioLines",
          "HardDrive",
          "PlugZap",
          "Activity",
          "AlertTriangle",
          "ExternalLink"
        ]
      }
    },

    "section_blueprints": {
      "nav": {
        "use": ["navigation-menu.jsx OR simple div + Button"],
        "content": ["Logo mark", "Manifest URL quick action", "Status pill"],
        "classes": "sticky top-0 z-50 backdrop-blur supports-[backdrop-filter]:bg-background/60 border-b border-border",
        "data_testids": {
          "copy_manifest": "nav-copy-manifest-button",
          "status_summary": "nav-status-summary"
        }
      },

      "hero": {
        "primary_elements": [
          "Brand lockup: Atmos 4K Only",
          "Subtitle: 4K + Dolby Atmos only streams via Real-Debrid",
          "Manifest URL code field",
          "Copy Manifest URL button",
          "Secondary: View manifest JSON (opens /api/manifest.json)"
        ],
        "hero_card": {
          "component": "Card",
          "treatment": "Glass-on-black: bg-white/5 border-white/10 shadow-[var(--shadow-elev-2)]",
          "inner": "Use mono font for URL; add subtle divider; include tooltip on copy"
        },
        "cta_buttons": {
          "primary": {
            "component": "Button",
            "variant": "default",
            "classes": "bg-[var(--gold)] text-black hover:bg-[var(--gold-2)] focus-visible:ring-[var(--focus)]",
            "data-testid": "hero-copy-manifest-button"
          },
          "secondary": {
            "component": "Button",
            "variant": "secondary",
            "classes": "bg-white/5 text-foreground hover:bg-white/8 border border-white/10",
            "data-testid": "hero-view-manifest-button"
          }
        }
      },

      "features": {
        "layout": "Bento grid: 1 col mobile, 2 col sm, 12-col lg with varied spans.",
        "cards": [
          {
            "title": "4K filtering",
            "icon": "HardDrive",
            "copy": "Only UHD streams returned. No 1080p clutter.",
            "data-testid": "feature-4k-card"
          },
          {
            "title": "Dolby Atmos filtering",
            "icon": "AudioLines",
            "copy": "Atmos-only audio tracks prioritized.",
            "data-testid": "feature-atmos-card"
          },
          {
            "title": "Real-Debrid integration",
            "icon": "PlugZap",
            "copy": "Premium debrid sources for stable playback.",
            "data-testid": "feature-real-debrid-card"
          }
        ],
        "micro_interaction": "On hover: card border brightens (white/15), subtle translate-y-[-2px], glow shadow (amber 10%)."
      },

      "installation": {
        "pattern": "3-step instruction cards with numbered badges.",
        "components": ["Card", "Badge", "Button", "Accordion"],
        "steps": [
          {
            "title": "Copy manifest URL",
            "detail": "Use the button to copy the manifest URL.",
            "data-testid": "install-step-copy"
          },
          {
            "title": "Open Stremio → Add-ons",
            "detail": "Paste the URL into ‘Addon Repository URL’.",
            "data-testid": "install-step-open-stremio"
          },
          {
            "title": "Install",
            "detail": "Confirm installation. Streams will be filtered automatically.",
            "data-testid": "install-step-install"
          }
        ],
        "faq": {
          "component": "Accordion",
          "items": [
            "Why only 4K?",
            "Why Real-Debrid required?",
            "What if no Atmos streams exist?"
          ],
          "data-testid": "installation-faq"
        }
      },

      "status_health": {
        "components": ["Card", "Badge", "Progress", "Skeleton"],
        "layout": "Two-column on md+: left summary, right details.",
        "badges": {
          "healthy": "bg-emerald-500/15 text-emerald-200 border-emerald-500/25",
          "degraded": "bg-amber-500/15 text-amber-200 border-amber-500/25",
          "down": "bg-red-500/15 text-red-200 border-red-500/25"
        },
        "fields": [
          { "label": "Real-Debrid", "data-testid": "status-real-debrid" },
          { "label": "Torrentio", "data-testid": "status-torrentio" },
          { "label": "Last checked", "data-testid": "status-last-checked" }
        ],
        "interaction": "Add a ‘Refresh status’ ghost button; show skeleton while loading; toast on success/failure.",
        "data_testids": {
          "refresh": "status-refresh-button",
          "panel": "status-panel"
        }
      },

      "configuration": {
        "components": ["Tabs", "Table", "Tooltip", "Alert"],
        "tabs": [
          {
            "key": "required",
            "label": "Required",
            "data-testid": "config-tab-required"
          },
          {
            "key": "optional",
            "label": "Optional",
            "data-testid": "config-tab-optional"
          }
        ],
        "table_columns": ["Variable", "Description", "Example"],
        "rows_required": [
          {
            "var": "REAL_DEBRID_API_TOKEN",
            "desc": "Real-Debrid API token used to resolve premium links.",
            "example": "<your_token>",
            "data-testid": "env-real-debrid-api-token"
          },
          {
            "var": "MONGO_URI",
            "desc": "MongoDB connection string for caching/telemetry.",
            "example": "mongodb://...",
            "data-testid": "env-mongo-uri"
          }
        ],
        "rows_optional": [
          {
            "var": "LOG_LEVEL",
            "desc": "Logging verbosity.",
            "example": "info",
            "data-testid": "env-log-level"
          }
        ],
        "alert": {
          "tone": "neutral",
          "copy": "Never paste tokens into public screenshots. This page lists variables only; it does not store secrets.",
          "data-testid": "config-security-alert"
        }
      }
    }
  },

  "motion_and_microinteractions": {
    "library": {
      "recommended": "framer-motion",
      "install": "npm i framer-motion",
      "usage_notes": [
        "Use for section entrance (fade+slide), hover lift on cards, and subtle CTA emphasis.",
        "Respect prefers-reduced-motion: reduce."
      ]
    },
    "principles": [
      "No universal transition: avoid transition-all.",
      "Buttons: hover brighten + 1px lift; active scale 0.98.",
      "Cards: hover border brighten + shadow bloom.",
      "Copy action: quick shimmer on URL field + toast confirmation.",
      "Scroll: section reveals staggered (80–140ms)."
    ],
    "suggested_motion_snippets": {
      "button": "transition-colors duration-200",
      "card": "transition-[box-shadow,border-color,background-color] duration-200",
      "focus": "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[hsl(var(--ring))] focus-visible:ring-offset-2 focus-visible:ring-offset-background"
    }
  },

  "texture_and_effects": {
    "noise_overlay_css": {
      "add_to_global_css": ".noise-overlay{position:absolute;inset:0;pointer-events:none;background-image:url('data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 width=%22120%22 height=%22120%22%3E%3Cfilter id=%22n%22%3E%3CfeTurbulence type=%22fractalNoise%22 baseFrequency=%220.9%22 numOctaves=%222%22 stitchTiles=%22stitch%22/%3E%3C/filter%3E%3Crect width=%22120%22 height=%22120%22 filter=%22url(%23n)%22 opacity=%220.35%22/%3E%3C/svg%3E');opacity:var(--noise-opacity);mix-blend-mode:overlay;}",
      "usage": "Place inside hero background wrapper; keep opacity low."
    },
    "vignette_css": {
      "add_to_global_css": ".vignette{position:absolute;inset:-1px;pointer-events:none;background:radial-gradient(1200px circle at 50% 20%, transparent 35%, rgba(0,0,0,0.75) 78%);}",
      "usage": "Hero only."
    }
  },

  "images": {
    "image_urls": [
      {
        "category": "hero_background",
        "description": "Dim cinema seating / theater ambience. Apply heavy dark overlay + vignette.",
        "url": "https://images.pexels.com/photos/7991127/pexels-photo-7991127.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940"
      },
      {
        "category": "hero_background_alt",
        "description": "Empty cinema with dark seats; good for subtle background.",
        "url": "https://images.pexels.com/photos/7234230/pexels-photo-7234230.jpeg?auto=compress&cs=tinysrgb&dpr=2&h=650&w=940"
      },
      {
        "category": "decorative_gold_texture",
        "description": "Optional subtle gold bokeh/texture for small accent (NOT large background).",
        "url": "https://images.unsplash.com/photo-1649347342713-843a51ed45f3?crop=entropy&cs=srgb&fm=jpg&ixlib=rb-4.1.0&q=85"
      }
    ]
  },

  "content_guidelines": {
    "manifest_url": "https://premium-atmos-tv.preview.emergentagent.com/api/manifest.json",
    "installation_copy_block": {
      "title": "Install in Stremio",
      "body": "Copy the manifest URL, open Stremio → Add-ons, paste into the repository URL field, then install.",
      "data-testid": "installation-instructions"
    },
    "feature_copy_tone": "Short, confident, technical. Avoid marketing fluff.",
    "status_copy": "Use explicit states: Healthy / Degraded / Down. Show last checked timestamp."
  },

  "accessibility": {
    "requirements": [
      "WCAG AA contrast: gold on black is fine; avoid low-contrast gray-on-black.",
      "Visible focus rings using --ring.",
      "Keyboard navigable: buttons, tabs, accordion.",
      "Respect prefers-reduced-motion.",
      "Use aria-label on icon-only buttons (copy, external link)."
    ]
  },

  "testing_attributes": {
    "rule": "All interactive and key informational elements MUST include data-testid in kebab-case.",
    "minimum_set": [
      "hero-copy-manifest-button",
      "hero-manifest-url",
      "installation-instructions",
      "status-panel",
      "status-real-debrid",
      "status-torrentio",
      "status-refresh-button",
      "config-tab-required",
      "config-tab-optional"
    ]
  },

  "implementation_notes_for_main_agent": {
    "instructions_to_main_agent": [
      "Set app to dark mode by default (add 'dark' class at root).",
      "Replace default CRA App.css centered header styles; do not center the whole app container.",
      "Use shadcn/ui components from /app/frontend/src/components/ui (Button, Card, Badge, Tabs, Table, Accordion, Tooltip, Sonner).",
      "Implement copy-to-clipboard with navigator.clipboard.writeText(manifestUrl) and show Sonner toast.",
      "Status section should poll /api/health (or equivalent) with a manual refresh button; show Skeleton while loading.",
      "Use mono font for URL/env vars; provide a small copy button next to manifest URL.",
      "Add subtle noise + vignette only in hero; keep gradients minimal and within restriction rules.",
      "Ensure every button/input/link/status field has data-testid."
    ],
    "recommended_new_dependencies": [
      {
        "name": "framer-motion",
        "why": "Entrance animations + hover micro-interactions",
        "install": "npm i framer-motion"
      }
    ]
  },

  "GRADIENT_RESTRICTION_RULE": {
    "prohibited": [
      "NEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element.",
      "Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc",
      "NEVER use dark gradients for logo, testimonial, footer etc",
      "NEVER let gradients cover more than 20% of the viewport.",
      "NEVER apply gradients to text-heavy content or reading areas.",
      "NEVER use gradients on small UI elements (<100px width).",
      "NEVER stack multiple gradient layers in the same viewport."
    ],
    "enforcement": "If gradient area exceeds 20% of viewport OR affects readability, THEN use solid colors",
    "allowed_usage": [
      "Section backgrounds (not content backgrounds)",
      "Hero section header content (background only)",
      "Decorative overlays and accent elements only",
      "Hero section with 2-3 mild color"
    ]
  },

  "General_UI_UX_Design_Guidelines": [
    "You must not apply universal transition. Eg: transition: all. This results in breaking transforms. Always add transitions for specific interactive elements like button, input excluding transforms",
    "You must not center align the app container, ie do not add .App { text-align: center; } in the css file. This disrupts the human natural reading flow of text",
    "NEVER: use AI assistant Emoji characters like 🤖🧠💭💡🔮🎯📚🎭🎬🎪🎉🎊🎁🎀🎂🍰🎈🎨🎰💰💵💳🏦💎🪙💸🤑📊📈📉💹🔢🏆🥇 etc for icons. Always use FontAwesome cdn or lucid-react library already installed in the package.json",
    "GRADIENT RESTRICTION RULE: NEVER use dark/saturated gradient combos (e.g., purple/pink) on any UI element. Prohibited gradients: blue-500 to purple 600, purple 500 to pink-500, green-500 to blue-500, red to pink etc",
    "NEVER use dark gradients for logo, testimonial, footer etc",
    "NEVER let gradients cover more than 20% of the viewport.",
    "NEVER apply gradients to text-heavy content or reading areas.",
    "NEVER use gradients on small UI elements (<100px width).",
    "NEVER stack multiple gradient layers in the same viewport.",
    "ENFORCEMENT RULE: Id gradient area exceeds 20% of viewport OR affects readability, THEN use solid colors",
    "How and where to use: Section backgrounds (not content backgrounds); Hero section header content; Decorative overlays and accent elements only; Hero section with 2-3 mild color; Gradients creation can be done for any angle say horizontal, vertical or diagonal",
    "Every interaction needs micro-animations - hover states, transitions, parallax effects, and entrance animations. Static = dead.",
    "Use 2-3x more spacing than feels comfortable. Cramped designs look cheap.",
    "Subtle grain textures, noise overlays, custom cursors, selection states, and loading animations: separates good from extraordinary.",
    "Before generating UI, infer the visual style from the problem statement (palette, contrast, mood, motion) and immediately instantiate it by setting global design tokens (primary, secondary/accent, background, foreground, ring, state colors), rather than relying on any library defaults. Don't make the background dark as a default step, always understand problem first and define colors accordingly",
    "Component Reuse: Prioritize using pre-existing components from src/components/ui when applicable; Create new components that match the style and conventions of existing components when needed; Examine existing components to understand the project's component patterns before creating new ones",
    "IMPORTANT: Do not use HTML based component like dropdown, calendar, toast etc. You MUST always use /app/frontend/src/components/ui/ only as a primary components as these are modern and stylish component",
    "Best Practices: Use Shadcn/UI as the primary component library for consistency and accessibility; Import path: ./components/[component-name]",
    "Export Conventions: Components MUST use named exports (export const ComponentName = ...); Pages MUST use default exports (export default function PageName() {...})",
    "Toasts: Use sonner for toasts; Sonner component are located in /app/src/components/ui/sonner.tsx",
    "Use 2–4 color gradients, subtle textures/noise overlays, or CSS-based noise to avoid flat visuals."
  ]
}
