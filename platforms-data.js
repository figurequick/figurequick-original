// Central Database of Platforms, Fee Structures, Comparisons, and High-Paying B2B Affiliate Offers

const DEFAULT_CONFIG = {
  brandName: "FigureQuick",
  tagline: "Instant E-Commerce & Payment Fee Calculators",
  siteUrl: "https://figurequick.com", // User updates this after free Netlify deploy
  chromeStoreUrl: "#chrome-extension",     // User updates this after Chrome Web Store publish
  proCheckoutUrl: "https://buy.stripe.com/test_placeholder", // User pastes Stripe Payment Link or LemonSqueezy URL
  proPrice: "$4.99/mo",
  proUnlockCode: "FIGUREQUICK-PRO-2026",      // Buyers receive this code on the Stripe/LemonSqueezy confirmation page
  adsensePublisherId: "",                  // Optional: e.g. "ca-pub-XXXXXXXXXXXXXXXX"

  // High-Paying Affiliate Links (User replaces these in the visual Owner Dashboard)
  affiliates: {
    shopify: {
      name: "Shopify",
      headline: "Cut Marketplace Commissions to 0%",
      OfferText: "Start your own store for $1/month for 3 months and stop paying 6.5%–15% marketplace referral cuts.",
      ctaText: "Claim $1/Mo Shopify Trial →",
      badge: "Pay $150/sale Affiliate",
      url: "https://www.shopify.com/?ref=YOUR_AFFILIATE_ID",
      commissionNote: "Pays up to $150 per referred merchant (Shopify Affiliate Program)"
    },
    mercury: {
      name: "Mercury Business Banking",
      headline: "Earn 4.5%+ Yield & $0 Wire Fees on Your Payouts",
      OfferText: "Stop losing 1.5% on instant payout fees. Get a free business bank account built for e-commerce & creators.",
      ctaText: "Get $200 Banking Bonus →",
      badge: "High-Converting B2B Offer",
      url: "https://mercury.com/?ref=YOUR_AFFILIATE_ID",
      commissionNote: "Pays $100–$250 per funded business account"
    },
    lemonsqueezy: {
      name: "Lemon Squeezy",
      headline: "Sell Digital Products Without Global Sales Tax Headaches",
      OfferText: "All-in-one payments, subscriptions, and global VAT/sales tax compliance for half the fee of Gumroad.",
      ctaText: "Switch to Lemon Squeezy Free →",
      badge: "50% Lower Fees than Gumroad",
      url: "https://www.lemonsqueezy.com/?ref=YOUR_AFFILIATE_ID",
      commissionNote: "Recurring revenue share / partner program"
    },
    wise: {
      name: "Wise Business",
      headline: "Save 3.5% on International Payment & Currency Fees",
      OfferText: "Pay overseas suppliers and receive multi-currency payouts at the real mid-market exchange rate.",
      ctaText: "Get a Free Fee-Free Transfer →",
      badge: "Saves ~3% on FX Fees",
      url: "https://wise.com/?ref=YOUR_AFFILIATE_ID",
      commissionNote: "Pays $15–$75 per activated business user"
    },
    quickbooks: {
      name: "QuickBooks / Keeper Tax",
      headline: "Auto-Deduct 100% of Your Processing & Platform Fees",
      OfferText: "Processing fees shaved thousands off your revenue this year. Make sure every cent is written off automatically.",
      ctaText: "Calculate Your Fee Tax Write-Off →",
      badge: "Save up to 30% at Tax Time",
      url: "https://quickbooks.intuit.com/?ref=YOUR_AFFILIATE_ID",
      commissionNote: "Pays $50–$125 per accounting signup"
    }
  }
};

const PLATFORMS = [
  {
    id: "stripe",
    name: "Stripe",
    category: "Payment Processor",
    shortDesc: "Standard online card processing for SaaS, e-commerce, and invoicing.",
    percentFee: 2.9,
    fixedFee: 0.30,
    intlExtraPercent: 1.5,
    currencyConvPercent: 1.0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "mercury",
    color: "#635bff",
    notes: "Standard US card rate is 2.9% + $0.30. International cards add +1.5%, and currency conversion adds +1.0%. Invoicing adds +0.4%.",
    pros: ["Industry-standard developer & checkout reliability", "No monthly fixed fee", "Supports 135+ currencies"],
    cons: ["1.5%–2.5% extra on international & currency conversions", "0.4% extra fee on Stripe Invoicing", "Strict chargeback dispute fees ($15)"]
  },
  {
    id: "paypal",
    name: "PayPal Business",
    category: "Payment Processor",
    shortDesc: "Digital wallet and checkout buttons for global e-commerce and invoices.",
    percentFee: 3.49,
    fixedFee: 0.49,
    intlExtraPercent: 1.5,
    currencyConvPercent: 3.0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "wise",
    color: "#0070ba",
    notes: "PayPal Checkout / Invoicing is 3.49% + $0.49. Standard credit/debit card fields are 2.99% + $0.49. International adds 1.5% + 3–4% FX spread.",
    pros: ["High buyer trust & Pay-in-4 built in", "Instant recognition globally", "No monthly fee for standard checkout"],
    cons: ["Higher base rate (3.49% + $0.49) than Stripe", "Steep 3%–4% currency conversion markup", "Known for sudden account holds on high-ticket spikes"]
  },
  {
    id: "square",
    name: "Square",
    category: "Payment Processor",
    shortDesc: "Omnichannel POS, online checkout, and invoices for retail and services.",
    percentFee: 2.9,
    fixedFee: 0.30,
    intlExtraPercent: 0,
    currencyConvPercent: 0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "mercury",
    color: "#1a1a1a",
    notes: "Online payments are 2.9% + $0.30. In-person tap/dip is 2.6% + $0.10. Manually keyed cards are 3.5% + $0.15.",
    pros: ["Seamless in-person POS + online sync", "Free online store & invoicing tier", "Fast next-day bank transfers"],
    cons: ["Higher rates for manually entered cards (3.5% + $0.15)", "Limited multi-currency support", "1.75% fee for instant payouts"]
  },
  {
    id: "shopify",
    name: "Shopify (Basic)",
    category: "E-Commerce Platform",
    shortDesc: "All-in-one online store builder with built-in Shopify Payments.",
    percentFee: 2.9,
    fixedFee: 0.30,
    intlExtraPercent: 1.5,
    currencyConvPercent: 1.5,
    subscriptionFeeMonthly: 39,
    recommendedAffiliate: "shopify",
    color: "#95bf47",
    notes: "0% marketplace referral fee when using Shopify Payments (only 2.9% + $0.30 card processing). Using a third-party gateway adds a 2% fee.",
    pros: ["0% marketplace commission (keep your brand & customer list)", "Highest converting checkout on the web (Shop Pay)", "$1/mo for first 3 months promo"],
    cons: ["$39/mo base subscription after trial", "2% extra fee if you don't use Shopify Payments", "Paid app add-ons can increase monthly overhead"]
  },
  {
    id: "etsy",
    name: "Etsy",
    category: "Marketplace",
    shortDesc: "Marketplace for handmade, vintage, print-on-demand, and digital goods.",
    percentFee: 9.5, // 6.5% transaction + ~3% payment processing
    fixedFee: 0.45, // $0.20 listing fee + $0.25 payment fixed fee
    intlExtraPercent: 2.5,
    currencyConvPercent: 2.5,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "shopify",
    color: "#f1641e",
    notes: "Combines 6.5% Etsy Transaction Fee (on item + shipping) + 3% + $0.25 Etsy Payments fee + $0.20 listing fee. Offsite Ads can add 12%–15%!",
    pros: ["Built-in marketplace buyer traffic", "Easy to launch with zero upfront monthly cost", "Great for testing new digital or handmade products"],
    cons: ["Effective fee is ~10%+ before Offsite Ads", "Mandatory 12%–15% Offsite Ads fee once you pass $10k/yr", "You don't own the customer email list"]
  },
  {
    id: "amazon",
    name: "Amazon (Referral + FBM/FBA)",
    category: "Marketplace",
    shortDesc: "World's largest retail marketplace with 8%–15% referral fees.",
    percentFee: 15.0,
    fixedFee: 0.99, // Individual plan or avg FBA pick/pack baseline
    intlExtraPercent: 0,
    currencyConvPercent: 1.5,
    subscriptionFeeMonthly: 39.99,
    recommendedAffiliate: "shopify",
    color: "#ff9900",
    notes: "Most categories charge a 15% referral fee (minimum $0.30). FBA fulfillment fees add $3.22–$6.00+ per unit depending on size/weight.",
    pros: ["Unmatched Prime buyer conversion rate", "FBA handles warehousing, packing, and shipping", "Massive search volume"],
    cons: ["15% referral fee + FBA storage/fulfillment fees eat 30%+ of revenue", "High return rates deducted from seller balance", "Strict account health policies"]
  },
  {
    id: "ebay",
    name: "eBay Managed Payments",
    category: "Marketplace",
    shortDesc: "Global auction and fixed-price marketplace for new and resale items.",
    percentFee: 13.25,
    fixedFee: 0.40,
    intlExtraPercent: 1.65,
    currencyConvPercent: 3.0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "shopify",
    color: "#e53238",
    notes: "Final Value Fee is 13.25% for most categories up to $7,500 (plus $0.40 per order; $0.30 for orders under $10).",
    pros: ["250 free listings per month", "Strong organic search for collectibles, electronics, and parts", "No monthly store subscription required"],
    cons: ["13.25% fee applies to the total amount (item + shipping + sales tax!)", "Promoted Listings often needed to rank", "Buyer-favored return window"]
  },
  {
    id: "tiktok",
    name: "TikTok Shop",
    category: "Marketplace",
    shortDesc: "Social commerce checkout embedded directly inside TikTok videos & lives.",
    percentFee: 8.0,
    fixedFee: 0.30,
    intlExtraPercent: 0,
    currencyConvPercent: 0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "shopify",
    color: "#00f2fe",
    notes: "Standard US referral fee is 8% (includes payment processing) for most categories. Affiliate creator commissions typically add 10%–20%.",
    pros: ["Lower base referral fee (8%) than Amazon or eBay", "Explosive viral discovery via TikTok creators", "Direct Shopify inventory sync available"],
    cons: ["Creator affiliate commissions (10–15%) stack on top", "Strict shipping SLA deadlines (must ship within 2–3 business days)", "High impulse-buy return rate"]
  },
  {
    id: "gumroad",
    name: "Gumroad",
    category: "Digital Products",
    shortDesc: "Creator platform for selling digital downloads, templates, and memberships.",
    percentFee: 12.9, // 10% Gumroad flat fee + 2.9% Stripe/PayPal processing
    fixedFee: 0.30,
    intlExtraPercent: 1.5,
    currencyConvPercent: 1.0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "lemonsqueezy",
    color: "#ff90e8",
    notes: "Gumroad charges a flat 10% fee PLUS card processing (2.9% + $0.30), totaling ~12.9% + $0.30 per sale. Discover marketplace sales cost 30%.",
    pros: ["Zero monthly fee—only pay when you make a sale", "Acts as Merchant of Record (handles global VAT/taxes)", "Built-inGumroad Discover marketplace"],
    cons: ["Very high 10% + 2.9% + $0.30 fee on every single sale", "30% cut on Discover referrals", "Limited checkout customization"]
  },
  {
    id: "lemonsqueezy",
    name: "Lemon Squeezy",
    category: "Digital Products",
    shortDesc: "Modern Merchant of Record for SaaS, digital products, and software license keys.",
    percentFee: 5.0,
    fixedFee: 0.50,
    intlExtraPercent: 1.5,
    currencyConvPercent: 1.0,
    subscriptionFeeMonthly: 0,
    recommendedAffiliate: "lemonsqueezy",
    color: "#ffc233",
    notes: "5% + $0.50 all-inclusive rate (includes card processing and global sales tax/VAT compliance as Merchant of Record).",
    pros: ["Less than half the cost of Gumroad (5% + $0.50 total)", "Built-in software license key generator & subscriptions", "Handles 100% of global VAT & US sales tax filings"],
    cons: ["+1.5% on international payments and +0.5% on PayPal", "Payouts run twice a month", "Focused purely on digital/SaaS (not physical goods)"]
  }
];

// 25 High-Intent Programmatic SEO Pages
const SEO_PAGES = [
  // Single Platform Calculators
  { slug: "stripe-fee-calculator", type: "single", primary: "stripe", title: "Stripe Fee Calculator (2026) — Exact Processing & Invoice Fees", h1: "Stripe Fee Calculator", metaDesc: "Calculate exact Stripe processing fees (2.9% + $0.30), international card surcharges, and reverse invoice amounts to net 100% of your payout." },
  { slug: "paypal-fee-calculator", type: "single", primary: "paypal", title: "PayPal Fee Calculator (2026) — Goods & Services + Invoice Rates", h1: "PayPal Business Fee Calculator", metaDesc: "Instant PayPal fee calculator for Goods & Services (3.49% + $0.49), standard card checkout, international fees, and reverse fee calculations." },
  { slug: "square-fee-calculator", type: "single", primary: "square", title: "Square Fee Calculator (2026) — POS, Online & Invoice Processing", h1: "Square Processing Fee Calculator", metaDesc: "Calculate Square payment processing fees for online orders (2.9% + $0.30), in-person POS taps, and invoices, plus your exact net profit margin." },
  { slug: "shopify-fee-calculator", type: "single", primary: "shopify", title: "Shopify Fee & Profit Margin Calculator (2026)", h1: "Shopify Fee & Profit Margin Calculator", metaDesc: "Calculate Shopify Payments fees, third-party gateway penalties, COGS, and net profit margin per order across Basic, Shopify, and Advanced plans." },
  { slug: "etsy-fee-calculator", type: "single", primary: "etsy", title: "Etsy Fee & Profit Calculator (2026) — Listing, 6.5% Transaction & Offsite Ads", h1: "Etsy Fee & Profit Margin Calculator", metaDesc: "See your true Etsy take-home profit after the $0.20 listing fee, 6.5% transaction fee, 3% + $0.25 Etsy Payments fee, and Offsite Ads." },
  { slug: "amazon-fba-fee-calculator", type: "single", primary: "amazon", title: "Amazon Seller Fee & Profit Margin Calculator (2026)", h1: "Amazon Referral & Fulfillment Fee Calculator", metaDesc: "Calculate Amazon's 15% referral fee, per-unit fulfillment costs, COGS, and net ROI before launching or repricing your product." },
  { slug: "ebay-fee-calculator", type: "single", primary: "ebay", title: "eBay Fee Calculator (2026) — 13.25% Final Value Fee & Net Profit", h1: "eBay Final Value Fee & Profit Calculator", metaDesc: "Calculate eBay's 13.25% + $0.40 Final Value Fee, shipping cost impact, and exact net payout per sale." },
  { slug: "tiktok-shop-fee-calculator", type: "single", primary: "tiktok", title: "TikTok Shop Fee & Affiliate Margin Calculator (2026)", h1: "TikTok Shop Seller Fee Calculator", metaDesc: "Calculate TikTok Shop's 8% referral fee, creator affiliate commissions, shipping costs, and net profit per order." },
  { slug: "gumroad-fee-calculator", type: "single", primary: "gumroad", title: "Gumroad Fee Calculator (2026) — True Cost of the 10% + Processing Fee", h1: "Gumroad Fee & Take-Home Calculator", metaDesc: "See exactly how much Gumroad takes (10% + 2.9% + $0.30) and how much you save by switching to a lower-fee digital checkout." },
  { slug: "lemonsqueezy-fee-calculator", type: "single", primary: "lemonsqueezy", title: "Lemon Squeezy Fee Calculator (2026) — Merchant of Record Pricing", h1: "Lemon Squeezy Fee & Margin Calculator", metaDesc: "Calculate Lemon Squeezy's 5% + $0.50 Merchant of Record fee and compare your net digital product revenue against Gumroad and Stripe." },

  // High-Intent Head-to-Head Comparisons
  { slug: "stripe-vs-paypal-calculator", type: "compare", primary: "stripe", secondary: "paypal", title: "Stripe vs PayPal Fee Calculator (2026) — Side-by-Side Cost Comparison", h1: "Stripe vs PayPal Fee Calculator", metaDesc: "Compare Stripe (2.9% + $0.30) vs PayPal (3.49% + $0.49) side-by-side on your exact order size, volume, and international sales." },
  { slug: "stripe-vs-square-calculator", type: "compare", primary: "stripe", secondary: "square", title: "Stripe vs Square Fee Calculator (2026) — Which Saves You More?", h1: "Stripe vs Square Fee Comparison Calculator", metaDesc: "Side-by-side payment fee calculator comparing Stripe and Square across online checkouts, invoices, and international cards." },
  { slug: "paypal-vs-square-calculator", type: "compare", primary: "paypal", secondary: "square", title: "PayPal vs Square Fee Calculator (2026) — Instant Cost Comparison", h1: "PayPal vs Square Fee Calculator", metaDesc: "See how much you save switching from PayPal's 3.49% + $0.49 rate to Square's 2.9% + $0.30 processing fee." },
  { slug: "shopify-vs-etsy-calculator", type: "compare", primary: "shopify", secondary: "etsy", title: "Shopify vs Etsy Fee Calculator (2026) — When Should You Switch?", h1: "Shopify vs Etsy Fee & Profit Comparison", metaDesc: "Find the exact monthly sales volume where Shopify's 0% commission beats Etsy's 6.5% transaction fee + payment fees." },
  { slug: "shopify-vs-amazon-calculator", type: "compare", primary: "shopify", secondary: "amazon", title: "Shopify vs Amazon Seller Fee Calculator (2026)", h1: "Shopify vs Amazon Profit Margin Calculator", metaDesc: "Compare keeping 97% of your revenue on Shopify vs paying Amazon's 15% referral fee on every order." },
  { slug: "shopify-vs-tiktok-shop-calculator", type: "compare", primary: "shopify", secondary: "tiktok", title: "Shopify vs TikTok Shop Fee Calculator (2026)", h1: "Shopify vs TikTok Shop Margin Comparison", metaDesc: "Compare TikTok Shop's 8% referral fee against Shopify's 2.9% + $0.30 rate and calculate your blended social commerce margin." },
  { slug: "etsy-vs-ebay-calculator", type: "compare", primary: "etsy", secondary: "ebay", title: "Etsy vs eBay Fee Calculator (2026) — Which Marketplace Pays More?", h1: "Etsy vs eBay Fee & Profit Calculator", metaDesc: "Compare Etsy's 9.5% combined fee vs eBay's 13.25% Final Value Fee side-by-side on your item price and shipping cost." },
  { slug: "amazon-vs-ebay-calculator", type: "compare", primary: "amazon", secondary: "ebay", title: "Amazon vs eBay Fee Calculator (2026) — Seller Profit Comparison", h1: "Amazon vs eBay Seller Fee Calculator", metaDesc: "Calculate and compare Amazon's 15% referral fee against eBay's 13.25% Final Value Fee to see where your product nets higher profit." },
  { slug: "gumroad-vs-lemonsqueezy-calculator", type: "compare", primary: "gumroad", secondary: "lemonsqueezy", title: "Gumroad vs Lemon Squeezy Fee Calculator (2026) — Save 50%+ on Fees", h1: "Gumroad vs Lemon Squeezy Fee Calculator", metaDesc: "See how much Gumroad's 10% + processing fee costs you per year compared to Lemon Squeezy's 5% + $0.50 flat rate." },
  { slug: "gumroad-vs-shopify-calculator", type: "compare", primary: "gumroad", secondary: "shopify", title: "Gumroad vs Shopify Fee Calculator (2026) — Creator Revenue Comparison", h1: "Gumroad vs Shopify Profit Calculator", metaDesc: "Calculate how much you save moving digital products or merch from Gumroad (12.9% fee) to Shopify (2.9% fee)." },

  // Specialized Business Profit & Pricing Calculators
  { slug: "reverse-invoice-fee-calculator", type: "single", primary: "stripe", title: "Reverse Payment Fee Calculator — How Much to Charge to Net 100%", h1: "Reverse Payment & Invoice Fee Calculator", metaDesc: "Need to receive an exact net payout after Stripe or PayPal fees? Calculate the exact gross invoice amount to pass processing fees to the buyer." },
  { slug: "ecommerce-profit-margin-calculator", type: "single", primary: "shopify", title: "E-Commerce Profit Margin & Markup Calculator (2026)", h1: "E-Commerce Net Profit Margin Calculator", metaDesc: "Calculate gross margin, net profit margin, COGS, shipping cost, and payment processing fees across 10 major platforms." },
  { slug: "international-payment-fee-calculator", type: "compare", primary: "stripe", secondary: "paypal", title: "International Payment & Currency Conversion Fee Calculator (2026)", h1: "International Card & FX Fee Calculator", metaDesc: "Calculate hidden cross-border card fees (+1.5%) and currency conversion markups (1%–4%) on Stripe, PayPal, and Etsy." },
  { slug: "marketplace-fee-comparison-chart", type: "compare", primary: "shopify", secondary: "amazon", title: "2026 E-Commerce Marketplace Fee Comparison Calculator (All 10 Platforms)", h1: "All-in-One Marketplace Fee Comparison", metaDesc: "Interactive side-by-side fee calculator comparing Shopify, Etsy, Amazon, eBay, TikTok Shop, Stripe, PayPal, Square, Gumroad, and Lemon Squeezy." },
  { slug: "digital-product-profit-calculator", type: "compare", primary: "lemonsqueezy", secondary: "gumroad", title: "Digital Product & Course Profit Calculator (2026)", h1: "Digital Product Fee & Revenue Calculator", metaDesc: "Calculate net revenue on ebooks, Notion templates, SaaS boilerplates, and online courses across Lemon Squeezy, Gumroad, Shopify, and Stripe." }
];

module.exports = { DEFAULT_CONFIG, PLATFORMS, SEO_PAGES };
