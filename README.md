# signoff-ledger

**Maker-checker sign-off + an append-only audit/decision ledger, domain-neutral.**

When an automated system performs a consequential, hard-to-reverse action, you usually want a human's *verbatim* authorization on record — and a second person to validate it. `signoff-ledger` gives you that as three tiny pieces:

1. **`SignoffFields`** — the five fields every governed entry carries: `verbatim_response`, `attribution`, `maker`, `checker`, `validated_at`.
2. **An append-only ledger** — `append_log_entry()` / `mark_validated()` over a transparent JSON file (swap in a DB later; the contract is stable).
3. **A `SignoffPolicy`** — *which* transitions require sign-off, declared as data (your sensitive transitions, not a hard-coded set).

## The moat

The valuable, hard-to-fake part is the **enforced discipline**: a gated transition cannot be recorded without a substantive verbatim rationale (`validate_entry(enforce_quality=True)` rejects empty/`"ok"`/punctuation-only), every entry names its maker and awaits a checker, and the log is append-only by construction. That combination — human authorization + maker/checker + substance floor + immutable trail — is what auditors and regulators actually ask for, and it's far cheaper to adopt as a primitive than to reconstruct after the fact. See [docs/MOAT.md](docs/MOAT.md).

## Install

```bash
pip install -e .
```

Zero runtime dependencies — pure standard library, Python 3.9+.

## Quickstart

```python
from pathlib import Path
from signoff_ledger import SignoffPolicy, build_signoff, SignoffFields, append_log_entry, validate_entry

# 1) Declare YOUR sensitive transitions.
policy = SignoffPolicy.of({"deploy_to_prod", "release_record", "execute_transfer"})

if policy.requires_signoff("deploy_to_prod"):
    entry = build_signoff(
        verbatim_response="Approved the prod deploy after staging soak passed and on-call ack'd.",
        attribution="Release Manager",
        outcome="approved",
        valid_outcomes={"approved", "rejected", "deferred"},   # YOUR outcome vocabulary
        context={"transition": "deploy_to_prod", "build": "v7.2.1"},
    )
    ok, errors = validate_entry(entry, enforce_quality=True)   # substance enforced
    assert ok, errors
    append_log_entry(Path("audit_log.json"),
                     payload={"event": "deploy_to_prod"},
                     signoff=SignoffFields(**{k: entry[k] for k in
                         ("verbatim_response", "attribution", "maker", "checker", "validated_at")}))
```

## What's here

- `SignoffFields`, `validate_entry(..., enforce_quality=, quality_check=)` — the field set + shape/substance validation
- `append_log_entry`, `mark_validated` — the append-only JSON ledger
- `SignoffPolicy`, `build_signoff(..., valid_outcomes=)` — declare gated transitions + build a validated sign-off

Full reference: [docs/API.md](docs/API.md). How to wire it into your system: [docs/FORKING.md](docs/FORKING.md).

## License

MIT — see [LICENSE](LICENSE).

<!-- POWERWEAVE-SEO:START -->

---

## About Powerweave Skunkworks

**Powerweave Skunkworks** is the **AI R&D division** of [Powerweave Software Services](https://powerweave.com) — a rapid-innovation lab that turns real-world product feedback into working, reusable, open-source building blocks. Working in parallel to the main engineering backlog, a lean, cross-functional team of product and technology specialists (UX, data, software engineering, and AI) fast-tracks high-priority ideas into validated modules ready for full-scale build-out.

**`signoff-ledger`** is one such building block — a **de-domained, MIT-licensed, dependency-light** component extracted from Powerweave's internal R&D and engineered to be forked into any SaaS or enterprise product.

- 🧪 **Powerweave Skunkworks on GitHub** — https://github.com/skunkworks-powerweave
- 🌐 **Powerweave** — https://powerweave.com
- 💼 **Powerweave on LinkedIn** — https://www.linkedin.com/company/powerweave

## About Powerweave

[Powerweave Software Services Pvt. Ltd.](https://powerweave.com) is a digital-transformation company founded in 2001 and headquartered in Mumbai, India. With **25+ years of experience**, **1,700+ professionals**, and **350+ global customers**, Powerweave builds platforms, processes, and teams across **enterprise eCommerce, AI-powered procurement, Microsoft Dynamics ERP, business services, and sustainability** — with a strong focus on **cutting-edge AI automation** that streamlines workflows, reduces manual errors, and accelerates decision-making. Powerweave is **ISO 27001:2013** certified.

**Explore Powerweave**
- 🌐 Website — https://powerweave.com
- 💼 LinkedIn — https://www.linkedin.com/company/powerweave
- 𝕏 Twitter / X — https://twitter.com/powerweave
- ▶️ YouTube — https://www.youtube.com/channel/UCE1t_rg38z4n5BAg29PDZFA
- 📘 Facebook — https://www.facebook.com/PowerweaveSoftwareSolutions/
- 🛒 Enterprise eCommerce — https://www.powerweave.com/solutions/enterprise-ecommerce/
- 📦 AI-Powered Procurement — https://www.powerweave.com/solutions/procurement/
- 🧮 Microsoft Dynamics ERP — https://www.powerweave.com/solutions/microsoft-dynamics-erp/
- 🌱 Snowkap — Sustainability — https://www.snowkap.com/
- 🎨 Powerweave Studio — https://www.powerweavestudio.com/
- 🧑‍💼 About Us & Leadership — https://www.powerweave.com/about-us/
- 🚀 Careers — https://www.powerweave.com/careers/

## Maintainers — Powerweave Skunkworks

- [Rajesh Patel](https://www.linkedin.com/in/rajesh-patel-7ba1164/)
- [Tarun Bhasin](https://www.linkedin.com/in/tarun-bhasin/)
- [Ayadi Mishra](https://www.linkedin.com/in/ayadimishra-climate-adaptation-and-ecosystem-restoration/)
- [Rahil Naik](https://www.linkedin.com/in/rahil-naik-b32244349/)

---
<sub><b>Keywords:</b> audit · maker-checker · signoff · governance · ledger · approval · compliance · Powerweave · Powerweave Skunkworks · AI R&D · open source · MIT · Python · forkable.</sub>

<!-- POWERWEAVE-SEO:END -->
