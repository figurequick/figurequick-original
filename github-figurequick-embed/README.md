# FigureQuick Embed

Free, embeddable calculators for your website — from [FigureQuick](https://figurequick.com), 231 free online calculators for finance, fitness, math, and more. No sign-up, no account, no cost for the free embed.

## Quick start (free embed)

Paste this snippet where you want a calculator to appear. Replace `mortgage-payment-calculator` with any calculator slug from the list below.

```html
<iframe src="https://figurequick.com/mortgage-payment-calculator.html?embed=1" width="100%" height="680" style="border:1px solid #243252;border-radius:14px;" loading="lazy"></iframe>
<p style="font-size:12px;margin-top:6px;">Powered by <a href="https://figurequick.com/mortgage-payment-calculator.html" target="_blank" rel="noopener">Mortgage Payment Calculator — FigureQuick</a></p>
```

The free embed shows a small "Powered by FigureQuick" line under the calculator. That is the only branding, and it is how the free version stays free.

See a working example in [`basic-embed.html`](basic-embed.html).

## White-label (no FigureQuick branding)

If you want the calculator on your site without our name on it, use a white-label key. White-label plans are $9/month for one calculator, $29/month for a whole category, or $79/month for all 231 calculators (annual plans available). Learn more and get a key at [figurequick.com/white-label.html](https://figurequick.com/white-label.html).

With a key, the embed URL becomes:

```html
<iframe src="https://figurequick.com/mortgage-payment-calculator.html?embed=1&wl=YOUR-WHITE-LABEL-KEY" width="100%" height="680" style="border:1px solid #243252;border-radius:14px;" loading="lazy"></iframe>
```

See a working example in [`white-label-embed.html`](white-label-embed.html) (replace `YOUR-WHITE-LABEL-KEY` with your key).

## Popular calculators

A few of the most-embedded calculators. The full list of 231 is at [figurequick.com](https://figurequick.com).

| Calculator | Embed URL |
| --- | --- |
| [Mortgage Payment Calculator](https://figurequick.com/mortgage-payment-calculator.html) | `mortgage-payment-calculator` |
| [Auto Loan Calculator](https://figurequick.com/auto-loan-calculator.html) | `auto-loan-calculator` |
| [Compound Interest Calculator](https://figurequick.com/compound-interest-calculator.html) | `compound-interest-calculator` |
| [EMI Calculator](https://figurequick.com/emi-calculator.html) | `emi-calculator` |
| [Loan Calculator](https://figurequick.com/loan-calculator.html) | `loan-calculator` |
| [Retirement Calculator](https://figurequick.com/retirement-calculator.html) | `retirement-calculator` |
| [401(k) Calculator](https://figurequick.com/401k-calculator.html) | `401k-calculator` |
| [BMI Calculator](https://figurequick.com/bmi-calculator.html) | `bmi-calculator` |
| [Body Fat Calculator](https://figurequick.com/body-fat-calculator.html) | `body-fat-calculator` |
| [Credit Card Payoff Calculator](https://figurequick.com/credit-card-payoff-calculator.html) | `credit-card-payoff-calculator` |
| [Salary Calculator](https://figurequick.com/salary-calculator.html) | `salary-calculator` |
| [Take-Home Pay Calculator](https://figurequick.com/take-home-pay-calculator.html) | `take-home-pay-calculator` |
| [Business Loan Calculator](https://figurequick.com/business-loan-calculator.html) | `business-loan-calculator` |
| [eBay Fee Calculator](https://figurequick.com/ebay-fee-calculator.html) | `ebay-fee-calculator` |
| [PayPal Fee Calculator](https://figurequick.com/paypal-fee-calculator.html) | `paypal-fee-calculator` |
| [Interest Calculator](https://figurequick.com/interest-calculator.html) | `interest-calculator` |

To embed any other calculator, use its slug from [figurequick.com](https://figurequick.com) in the same URL pattern: `https://figurequick.com/<slug>.html?embed=1`.

## How it works

- The calculator runs entirely on FigureQuick's site inside the iframe. There is nothing to install and no JavaScript to maintain on your end.
- The embed hides the site header, footer, and navigation, so only the calculator itself shows.
- Free embeds carry the "Powered by FigureQuick" attribution line. White-label embeds (with a key) show no FigureQuick branding.

## License

MIT — see [LICENSE](LICENSE). You are free to use, copy, and adapt the example code in this repo.

## Links

- Calculators: [figurequick.com](https://figurequick.com)
- White-label embeds: [figurequick.com/white-label.html](https://figurequick.com/white-label.html)
- Contact: [contact@figurequick.com](mailto:contact@figurequick.com)

Built by [FigureQuick](https://figurequick.com) — free calculators for home buying, taxes, fitness, and more.
