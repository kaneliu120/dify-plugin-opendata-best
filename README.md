# OpenData Shop for Dify

[![GitHub Wiki](https://img.shields.io/badge/docs-GitHub%20Wiki-0969da)](https://github.com/kaneliu120/dify-plugin-opendata-best/wiki) [![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/kaneliu120/dify-plugin-opendata-best)

**All 127 Actors and Workers on every channel:** [docs/ACTORS_AND_CHANNELS.md](docs/ACTORS_AND_CHANNELS.md) · [Apify Store](https://apify.com/lentic_clockss) · [API.market store](https://api.market/store/opendata-best) · [Actor wiki directory](https://kaneliu120.github.io/wiki/apify-actors/)

Structured public web data for Dify agents, chatflows and workflows.

OpenData Shop turns public web data sources (live list: https://ai.opendata.best/packs)
into one consistent API: e-commerce marketplaces
(Amazon, Walmart, eBay, Etsy, Shopee, Mercado Libre and more), travel and hotels (Booking.com, Agoda,
Airbnb, Expedia), job boards (Indeed, Glassdoor, Seek), real-estate portals (Zillow, Rightmove,
Idealista), local business directories (Google Maps, Yelp, Kompass, ThomasNet), events and food
delivery. Every row is one entity: one product, one listing, one job posting, one hotel, one business.

- Source: https://github.com/kaneliu120/dify-plugin-opendata-best
- Service: https://shop.opendata.best
- Contact: kane@opendata.best

## Tools

| Tool | What it does | Cost |
|---|---|---|
| Search data sources (`search_sources`) | Find sources by site or category word (amazon, hotels, jobs, maps). | Free |
| Describe a data source (`describe_source`) | Endpoints, input schema, example call, price per row, row limits. | Free |
| Run data extraction (`run_extraction`) | Collect rows from one endpoint of one source. | Per delivered row |
| Get job results (`get_job_results`) | Read the remaining rows of a long job. Re-reading is free. | Per new row |
| Account balance and usage (`get_account_usage`) | OpenData balance, held amount, rows in the last 24 h. | Free |

## Setup

1. Create an account at [shop.opendata.best](https://shop.opendata.best) and generate an API key
   (it starts with `odk_`). New accounts can claim a US$1 free credit once on the [Balance page](https://shop.opendata.best/pages/account/balance) (verified email needed).
2. In Dify, open **Plugins**, install **OpenData Shop** (from the Marketplace, from this GitHub
   repository, or by uploading the `.difypkg` file from the
   [latest release](https://github.com/kaneliu120/dify-plugin-opendata-best/releases/latest)).
3. Open the plugin, click **Authorize** and paste the API key. The key is checked with the free
   `get_account_usage` call, so saving it never costs anything.

### Connection requirements

The plugin calls one fixed HTTPS endpoint, `https://ai.opendata.best/mcp`, declared in
`manifest.yaml` under `network.domains`. Self-hosted Dify installations need outbound HTTPS access
to `ai.opendata.best`. No other host is contacted.

## Usage

### In an Agent or Chatflow

Add the five tools to an Agent node and ask, for example:

- "Which data sources do you have for real estate?"
- "Find 5 coffee grinders on Amazon US with price and rating."
- "List 10 data engineer jobs in Berlin from Indeed."

The agent follows the built-in workflow: `search_sources`, then `describe_source`, then
`run_extraction` with a small row cap.

### In a Workflow

Use **Run data extraction** as a tool node:

| Field | Example |
|---|---|
| Site slug | `amazon-com` |
| Endpoint | `search` |
| Arguments (JSON) | `{"keywords": ["coffee grinder"], "market": "US"}` |
| Max rows | `5` |

The node returns a JSON output (`rows`, `rowCount`, `jobId`, `status`, `done`, `nextOffset`, `meta`)
and a text output with a summary plus the rows, ready for an LLM node. When `done` is `false`,
connect a **Get job results** node with the `jobId` and `nextOffset`.

## Pricing

Usage-based: each delivered row is charged from your prepaid OpenData balance (default
US$0.005 per row; each source shows its own price in `describe_source`). Zero-row results, input
errors, source failures and timeouts are never charged. The plugin itself is free and open source
(MIT).

## Data policy

OpenData Shop provides access to publicly available data from websites, collected in compliance
with applicable laws, robots.txt directives and website terms of service. It does not bypass access
controls, CAPTCHAs or authentication systems. See
[Data Collection Compliance](https://kaneliu120.github.io/opendata-best-docs/compliance/) and
[PRIVACY.md](PRIVACY.md).

## Development

```bash
pip install -r requirements.txt pytest
pytest -q
dify plugin package . -o opendata_best-0.1.0.difypkg
```

## License

MIT
