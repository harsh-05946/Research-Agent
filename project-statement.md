## Problem Statement

We need to design a reliable **LangGraph-based company research agent** that generates recruiter-grade memos from Bullhorn `ClientCorporation` records using external data sources (WithIntelligence, SEC/FMP, ProAPI, Tavily). Two alternative designs exist: **Plan A**, a lighter-weight graph with simple state and a few parallel research nodes, and **Plan B**, a more structured, evidence-driven architecture with explicit dimensions (overview, leadership, AUM, culture, etc.), identity resolution, and consistency auditing. The core problem is to determine which architecture better balances **technical feasibility in LangGraph** (state design, reducers, node wiring, tool integration, cost control) with **scientific research effectiveness** (grounding in ATS data, source precedence, evidence handling, and hallucination resistance), and to decide how to phase implementation from MVP to production.


## Proposed Company Research Workflow

Note: The following is a high-level overview of a proposed workflow. Use this as a guide to build the workflow, but feel free to deviate from it if you have a better idea. The goal is to build a comprehensive approach using multiple tools avaialable to us.

Publically available tools:
- SEC
- Financial Modeling Prep
- Tavily

Private tools: [Keys will be provided later]
- With Intelligence
- Bullhorn
- ProAPIs

### Why this exists (the problem)
- Recruiters and researchers need a single, trustworthy company brief from a Bullhorn ClientCorporation ID.
- The web has facts spread across many places (official sites, With Intelligence, SEC, LinkedIn, news, reviews).
- Numbers (like AUM) and names (like partners) must be correct and clearly sourced.

This workflow automates the research into small, reliable steps that collect evidence, write sections, and verify consistency before producing a final memo.

---

## High-level workflow
1) ATS Grounding
- Load the Bullhorn company record by ID and treat it as the identity baseline (name, website, industry, description).

2) Identity Resolution & Enrichment
- Match the company to external sources (With Intelligence firm/manager, public tickers/CIK when relevant) and confirm official profiles (website, LinkedIn, Crunchbase).

3) Topic Agents (run in parallel)
- Six focused agents collect evidence by topic: fundamentals, leadership, financial capacity (AUM), founding story, outlook/strategy, culture/careers.

4) Evidence Curation
- Deduplicate and rank the best evidence (quality and recency) per section.

5) Section Writing
- Draft each section from curated evidence + ATS baseline, at the planned depth.

6) Consistency & Grounding QA
- Cross-check drafts against ATS facts and the actual evidence; flag any conflicts; prevent hallucinated numbers.

7) Final Assembly (and optional Memory)
- Assemble the 10 sections into a clean markdown memo; optionally store key facts for reuse later.

---

## What each node collects (with simple data tags)

### 1) ATS Grounding
- Collects: identity_basics, ats_description
- Examples: company name, website, industry, address, founding hints
- Suggested tools: bullhorn_get_company


### 2) Identity Resolution & Enrichment
- Collects: identity_match, external_ids, profile_urls
- Examples: WithInt firm/manager match, WithInt manager_id, tickers, CIK, website/LinkedIn/Crunchbase URLs
- Suggested tools: with_search_firms_tool, with_search_managers_tool, tavily_overview_search_tool, people_search_company_tool, fmp_company_profile_tool



### 3) Topic Agents (Parallel)

- Fundamentals / Market Positioning (Node: fundamentals_research)
  - Collects: fundamentals_data, positioning_data, market_significance_data, light_outlook_data
  - Examples: strategies, asset classes, regions, client types, notable themes
  - Suggested tools: tavily_overview_search_tool, tavily_strategy_news_search_tool (uses WithInt data in state)
- Leadership / Executives (Node: leadership_research)
  - Collects: leadership_data, founders_data
  - Examples: partners, founders, C‑suite, key portfolio managers, team/leadership page references
  - Suggested tools: people_search_people_tool, tavily_leadership_search_tool (optionally WithInt contacts)
- Financial Capacity / AUM (Node: financial_capacity_research)
  - Collects: aum_data, funds_aum_data, public_equity_aum_data
  - Examples: latest manager AUM, AUM date/type/currency, fund‑level AUM, 13F equity AUM if applicable
  - Suggested tools: with_manager_aums_tool, tavily_aum_search_tool, sec_13f_filings_tool, fmp_13f_aum_tool
- Founding Story (Node: founding_story_research)
  - Collects: founding_story_data, founders_data, founding_year_data
  - Examples: who founded it, when/where, the “why” story from interviews or official pages
  - Suggested tools: tavily_overview_search_tool, tavily_strategy_news_search_tool, people_search_people_tool
- Outlook / Strategy / Aspirations (Node: outlook_strategy_research)
  - Collects: outlook_data, aspiration_data, future_goals_data, market_significance_data
  - Examples: fund launches/closures, expansions, pivots, big mandates, partnerships, stated ambitions
  - Suggested tools: tavily_strategy_news_search_tool
- Career Growth & Culture (Node: culture_career_research)
  - Collects: career_growth_data, company_culture_data
  - Examples: values, promotion paths, team structures, Glassdoor/reviews themes, hiring/careers pages
  - Suggested tools: tavily_culture_reviews_search_tool, tavily_overview_search_tool, people_search_people_tool (optional)

### 4) Evidence Curation
- Collects: curated_evidence
- Examples: Top evidence snippets per section, deduplicated and ranked by source quality and recency
- Suggested tools: none (pure code)

### 5) Section Writing
- Collects: drafts (per section with confidence and caveats)
- Examples: 10 sections drafted from curated evidence and ATS facts at the chosen depth
- Suggested tools: none (LLM-only)

### 6) Consistency & Grounding QA
- Collects: discrepancy_flags, cleaned_drafts
- Examples: flags when ATS founder/year conflicts with web sources; ensures AUM numbers tie to specific evidence
- Suggested tools: none (LLM-only)

### 7) Final Assembly & Memory
- Collects: final_report_markdown, key_facts_memory (optional)
- Examples: completed memo, plus stored AUM/leaders/strategies with as‑of timestamps (for future reuse)
- Suggested tools: none (code; optional DB/vector store)

---

## The 10 sections you’ll get in the final memo
1. Short Overview of the Company (overview)
2. Current Partners / Executives (leadership)
3. Financial / Business Capacity (AUM) (financial_capacity)
4. Founding Story (founding_story)
5. Current Business Outlook (business_outlook)
6. Significance in the Market (market_significance)
7. Aspiration (aspiration)
8. Company Future and Goals (future_goals)
9. Professional Career Growth Opportunity (career_growth)
10. Company Culture (culture)

---

## Data quality: clear precedence
- Identity: Bullhorn → With Intelligence → Web/LinkedIn/press
- AUM: With Intelligence → SEC/FMP (13F equity) → web mentions (never override stronger sources)
- Leadership: Official team pages → With Intelligence contacts → LinkedIn/press
- Narrative (story, outlook, culture): Web/news/reviews, complemented by WithInt strategy/funds context

---

## How compilation and QA work (in simple terms)
- Collect then curate: Each agent gathers focused evidence; we keep only the best sources per topic.
- Write then verify: Sections are drafted from ATS + curated evidence; numbers and names must trace back to a specific source.
- Don’t fight ATS without proof: We never replace ATS core identity facts unless multiple strong sources disagree; conflicts are flagged.
- Assemble cleanly: The 10 sections are stitched together into a readable, client-ready markdown memo.
- Remember what matters: Optionally store stable facts (AUM, leaders, strategies) with dates so reruns are faster and more consistent.

---

## Quick glossary of data tags
- identity_basics: Name, website, industry from ATS
- identity_match: Canonical name/domain confirmation and matching confidence
- external_ids: WithInt manager_id, ticker(s), CIK
- profile_urls: Website, LinkedIn, Crunchbase
- fundamentals_data: What the firm does (strategies, regions, client base)
- leadership_data: Partners, founders, C‑suite, key PMs
- aum_data: Manager‑level AUM with date/type/currency
- funds_aum_data: Fund‑level AUM/strategy details
- public_equity_aum_data: Equity AUM from 13F (subset view)
- founding_story_data: Who/when/where/why of founding
- outlook_data: Launches, pivots, expansions, partnerships, trajectory
- aspiration_data: Stated ambitions and directional goals
- future_goals_data: Concrete near‑term plans announced publicly
- market_significance_data: Rankings, notable coverage, third‑party recognition
- career_growth_data: Roles, pathways, promotion/structure hints
- company_culture_data: Values, reviews, work/life themes
- curated_evidence: Deduped, ranked snippets per section
- drafts: Written sections with confidence + caveats
- discrepancy_flags: Notes of conflicts between sources
- final_report_markdown: The assembled memo delivered to stakeholders


## Workflow Diagram
![image.png](image.png)

```flow-chart
title Company Research Memo Generation Flow
direction right

// Nodes and groups
Input Bullhorn ClientCorporation ID [shape: oval, color: lightblue, icon: file-text]

ATS Grounding [color: blue, icon: database]
Identity Resolution and Enrichment [color: blue, icon: search]

Topic Agents [color: green, icon: layers] {
  Fundamentals and Market Positioning [color: green, icon: bar-chart]
  Leadership and Founders [color: green, icon: users]
  Financial Capacity and Assets Under Management [color: green, icon: dollar-sign]
  Founding Story [color: green, icon: book-open]
  Outlook and Strategy [color: green, icon: trending-up]
  Career and Culture [color: green, icon: briefcase]
}

Evidence Curation [color: orange, icon: file-plus]
Section Writing [color: orange, icon: edit]
Consistency and Grounding QA [color: orange, icon: check-square]
Final Assembly and Memory [color: purple, icon: archive]
Output Client Ready Company Research Memo [shape: oval, color: lightgreen, icon: send]

// Relationships
Input Bullhorn ClientCorporation ID > ATS Grounding
ATS Grounding > Identity Resolution and Enrichment



Evidence Curation > Section Writing
Section Writing > Consistency and Grounding QA
Consistency and Grounding QA > Final Assembly and Memory
Final Assembly and Memory > Output Client Ready Company Research Memo
Identity Resolution and Enrichment > Topic Agents
Topic Agents > Evidence Curation
```

## Tools Appendix

Here’s the clean list your dev needs: **all tools + the concrete HTTP endpoints to hit** for this LangGraph company-research stack.

I’ll group them by data source and keep the mapping 1:1 with the “tools” we’ve been talking about.

---

## 1. Bullhorn ATS – Ground Truth

**Purpose in graph**

* Load `ClientCorporation` as your **identity ground truth**.
* You already have your internal Bullhorn wrapper; below are the REST endpoints it ultimately hits.

**Base pattern**

Bullhorn REST base (after login):

* `https://rest{swimlane}.bullhornstaffing.com/rest-services/{corpToken}` ([bullhorn.github.io][1])

**Key endpoints**

1. **Get ClientCorporation by ID**
   Tool: `bullhorn_get_company`

   * `GET {base_url}/entity/ClientCorporation/{id}`
   * Returns the company fields you store in Bullhorn (name, industry, phone, website, custom fields, etc.). ([bullhorn.github.io][1])

2. *(Optional)* **Search ClientCorporation by name**
   Tool: `bullhorn_search_client_corporation` (if you want fuzzy lookup)

   * `GET {base_url}/search/ClientCorporation?query=name:{escaped_name}*`
   * Used only if you ever want to lookup by name instead of ID.


```python
from bullhorn import EntityClient
from bullhorn.auth import BHAuth
import requests
import beautifulsoup4
auth = BHAuth(env_file_path=".env", enable_file_credentials=True)
client_corporation_client = EntityClient(auth=auth, entity_type="ClientCorporation")
fields = 'id,address(address1,address2,city,countryCode,countryID,countryName,state,timezone,zip),businessSectorList,companyDescription,companyURL,culture,dateFounded,linkedinProfileName,name,numEmployees,numOffices,phone,revenue,tickerSymbol'
cc_data = client_corporation_client.get_entity_data(1644, fields=fields)

# Parse the company description as plain text
if 'data' in cc_data and cc_data['data'] and 'companyDescription' in cc_data['data'] and cc_data['data']['companyDescription']:
    cc_description = cc_data['data']['companyDescription']
    soup = BeautifulSoup(cc_description, 'html.parser')
    cc_description = soup.get_text()
    print(cc_description)
else:
    print("No company description found")
```
---

## 2. With Intelligence API – Private Funds / Firms / AUM

**Base URL**

All resources below use the same base:

* `https://api-pam.pageant.digital/api/v1` ([With API][2])

### 2.1 Funds

Tool: `with_manager_funds_tool`

* **Endpoint:**
  `GET https://api-pam.pageant.digital/api/v1/funds` ([With API][2])
* **Usage in workflow:**

  * Filter by `management_company.id` or other params on your side to get **all funds for a given manager**.
* **Key fields:** `id`, `name`, `inception_date`, `latest_aum`, `assets_in_strategy`, `currency`, `management_company`, `primary_strategies`, `domiciles`, `updated_on`, etc. ([With API][2])

### 2.2 AUMs (Manager-level AUM history)

Tool: `with_manager_aums_tool`

* **Endpoint:**
  `GET https://api-pam.pageant.digital/api/v1/aums` ([With API][3])
* **Typical query pattern:**

  * `?entity_type=2&entity_id={manager_id}`

    * `entity_type = 2` means **Manager Firm**. ([With API][3])
* **Key fields:** `id`, `entity_type`, `entity_id`, `as_of`, `aum_type`, `aum`, `currency`, `is_estimate`, etc. ([With API][3])

### 2.3 Managers (Manager Firms)

Tool: `with_search_managers_tool`

* **Endpoint:**
  `GET https://api-pam.pageant.digital/api/v1/managers` ([With API][4])
* **Usage:**

  * Search managers by `name` (and optionally other filters) to find the **manager firm** matching the Bullhorn company.
* **Key fields:** `id`, `name`, `city`, `country`, `website`, `telephone`, `asset_classes`, `primary_strategies`, `secondary_strategies`, `funds_count`, `updated_on`, etc. ([With API][4])

### 2.4 Firms (Entity-level firm lookup)

Tool: `with_search_firms_tool`

* **Endpoint:**
  `GET https://api-pam.pageant.digital/api/v1/firms` ([With API][5])
* **Usage:**

  * Search firms by `name`, then filter by `type` (e.g., `manager`, `institutional_investor`, etc.) to identify if this is the **right firm record** for your Bullhorn company.
* **Key fields:** `id`, `type` (manager, institutional_investor, consultant, fund), `name`, `country`, `city`, `active`. ([With API][5])

### 2.5 Persons (Optional: contacts / key people)

Tool: `with_persons_tool` (optional)

* **Endpoint (collection):**
  `GET https://api-pam.pageant.digital/api/v1/persons` *(pattern inferred from docs index; confirm in your Postman collection)* ([With API][6])
* **Endpoint (single person):**
  `GET https://api-pam.pageant.digital/api/v1/persons/{PersonId}` (from docs index). ([With API][6])
* **Key fields:** `id`, `name`, `first_name`, `last_name`, `email`, `created_on`, `updated_on`. ([With API][6])

You’ll mostly lean on **Managers + AUMs + Funds** for:

* AUM
* strategies
* domiciles
* platform breadth.

```python
import os
from typing import Any, Dict, List, Optional
from dotenv import load_dotenv
import httpx

def require_env(name: str) -> str:
    v = os.getenv(name)
    if not v:
        raise RuntimeError(f"Missing environment variable: {name}")
    return v

def login(client: httpx.Client, base_url: str, login_path: str, x_token: str, x_api_key: str, website: str,
          username: str, password: str) -> str:
    url = f"{base_url}{login_path}"
    headers = {"X-Token": x_token, "x-api-key": x_api_key, "website": website}
    files = {"username": (None, username), "password": (None, password)}
    resp = client.post(url, headers=headers, files=files, timeout=60.0)
    resp.raise_for_status()
    data = resp.json()
    token = data.get("api_key") or data.get("token") or data.get("key")
    if not token:
        raise RuntimeError("Login succeeded but api_key/token missing from response")
    return token

def auth_headers(x_token: str, x_api_key: str, website: str, auth_token: str) -> Dict[str, str]:
    return {
        "X-Token": x_token,
        "x-api-key": x_api_key,
        "X-AUTH-TOKEN": auth_token,
        "website": website,
    }

def get_page(client: httpx.Client, base_url: str, endpoint: str, headers: Dict[str, str],
             params: Optional[Dict[str, Any]] = None) -> List[dict]:
    url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
    resp = client.get(url, headers=headers, params=params or {}, timeout=60.0)
    resp.raise_for_status()
    data = resp.json()
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        for k in ("data", "results", "items"):
            if k in data and isinstance(data[k], list):
                return data[k]
        return [data]
    return []

def search_firms_manager(client: httpx.Client, base_url: str, headers: Dict[str, str],
                         keyword: str, limit: int = 5) -> List[dict]:
    params = {"page": 1, "limit": limit, "type": "manager", "keyword": keyword, "sort": "name", "order": "ASC"}
    return get_page(client, base_url, "v1/firms", headers, params)

def search_managers_by_name(client: httpx.Client, base_url: str, headers: Dict[str, str],
                            name: str, limit: int = 5) -> List[dict]:
    params = {"page": 1, "limit": limit, "name": name, "show_fund_count": "1", "sort": "name", "order": "ASC"}
    return get_page(client, base_url, "v1/managers", headers, params)

def get_manager_detail(client: httpx.Client, base_url: str, headers: Dict[str, str],
                       manager_id: int) -> Optional[dict]:
    items = get_page(client, base_url, "v1/managers", headers, {"manager": str(manager_id), "limit": 1})
    return items[0] if items else None

def get_firm_aums(client: httpx.Client, base_url: str, headers: Dict[str, str],
                  firm_id: int, entity_type: int = 2, limit: int = 100) -> List[dict]:
    params = {"page": 1, "limit": limit, "entity_id": firm_id, "entity_type": entity_type, "sort": "asOf", "order": "DESC"}
    return get_page(client, base_url, "v1/aums", headers, params)

def main():
    load_dotenv()

    base_url = require_env("WITH_BASE_URL")
    login_path = require_env("WITH_LOGIN_PATH")
    username = require_env("WITH_USERNAME")
    password = require_env("WITH_PASSWORD")
    x_token = require_env("WITH_X_TOKEN")
    x_api_key = require_env("WITH_X_API_KEY")
    website = require_env("WITH_WEBSITE_HEADER")  # hedgemap | privateequity | altcredit

    firm_keyword = "BlackRock"
    manager_name = "BlackRock"

    with httpx.Client() as client:
        token = login(client, base_url, login_path, x_token, x_api_key, website, username, password)
        headers = auth_headers(x_token, x_api_key, website, token)

        # Search firms (manager-type)
        firms = search_firms_manager(client, base_url, headers, firm_keyword, limit=5)
        print(f"Firms (type=manager) for {firm_keyword!r}: {len(firms)}")
        first_firm = firms[0] if firms else None
        if first_firm:
            print("First firm:", first_firm)

        # Search managers by name
        managers = search_managers_by_name(client, base_url, headers, manager_name, limit=5)
        print(f"Managers for {manager_name!r}: {len(managers)}")
        first_manager = managers[0] if managers else None
        if first_manager:
            print("First manager:", first_manager)

        # Get manager detail by id
        if first_manager:
            manager_id = first_manager.get("id") or first_manager.get("managerId")
            if manager_id:
                detail = get_manager_detail(client, base_url, headers, int(manager_id))
                print("Manager detail:", detail)

        # Get AUM for the firm (entity_type=2 means manager)
        if first_firm:
            firm_id = first_firm.get("id") or first_firm.get("firmId")
            if firm_id:
                aums = get_firm_aums(client, base_url, headers, int(firm_id), entity_type=2, limit=100)
                print(f"AUMs for firm {firm_id}:", len(aums))
                if aums[:1]:
                    print("Most recent AUM record:", aums[0])

if __name__ == "__main__":
    main()
```
---

## 3. ProAPIs / iScraper – People & Company Search

**Base URL**

* `https://api.proapis.com/iscraper/v4` ([proapis.com][7])

**Important legal note:**
LinkedIn has an active lawsuit against ProAPIs over alleged unauthorized scraping of LinkedIn data. If you use this, do it under guidance from legal/compliance and in line with ProAPIs’ and LinkedIn’s terms. ([linkedin.com][8])

**Tools (your abstraction layer)**

1. `people_search_company_tool`

   * Wraps: **ProAPIs company search endpoint** under `.../iscraper/v4/...`
   * Use it to get:

     * official name
     * website
     * LinkedIn URL
     * size, industry, HQ, etc.

2. `people_search_people_tool`

   * Wraps: **ProAPIs person search endpoint** under the same base version.
   * Use it to get:

     * person name, title, current company, location
     * profile URL.

**Exact paths:**
ProAPIs exposes multiple endpoints under `/iscraper/v4` (company search, person search, enrichment, etc.), but the detailed route names require authenticated docs access. The dev should reference ProAPIs’ official docs dashboard for the exact paths and request schema under that versioned base. ([docs.proapis.com][9])

---

## 4. Tavily – Web / News / Reviews / Careers

**Base URL**

* `https://api.tavily.com` ([Hugging Face][10])

### 4.1 Search – main research workhorse

Tool set (all wrap the same endpoint with different prompts):

* `tavily_overview_search_tool`
* `tavily_leadership_search_tool`
* `tavily_aum_search_tool`
* `tavily_strategy_news_search_tool`
* `tavily_culture_reviews_search_tool`

**Endpoint**

* `POST https://api.tavily.com/search` ([docs.tavily.com][11])

**Key request fields (JSON body)** (per Tavily Search API doc):

* `query: string` (required)
* `topic: "general" | "news" | "finance"`
* `search_depth: "basic" | "advanced"`
* `max_results: int` (0–20)
* `include_answer: bool | "basic" | "advanced"`
* `include_raw_content: bool | "markdown" | "text"`
* `time_range: "day" | "week" | "month" | "year" | ...`
* etc. ([docs.tavily.com][11])

Auth: `Authorization: Bearer tvly-...` header. ([docs.tavily.com][11])

You don’t need to expose Tavily’s other endpoints (`/extract`, `/crawl`) for this project.

---

## 5. SEC / 13F Layer – Option A: sec-api.io

If you want a dedicated SEC service, you can use **sec-api.io**’s Form 13F APIs. ([sec-api.io][12])

**Base URL**

* `https://api.sec-api.io`

**Relevant endpoints**

1. **13F Institutional Ownership / Holdings**
   Tool: `sec_13f_holdings_tool`

   * Uses the **Form 13F Institutional Ownership API** via the Query API. ([sec-api.io][12])
   * POST to `https://api.sec-api.io?` with a JSON payload specifying:

     * `query`: filter on CIK and `formType: "13F-HR"`
     * Usually done via their `QueryApi` client, which wraps the underlying routes.

2. **Generic SEC Query API**
   Tool: `sec_query_tool` (optional)

   * Same base, different query JSON for other form types (10-K, ADV, etc.) if you expand later.

Given their docs are SDK-driven, for exact route patterns your dev should use the official Python SDK or curl examples in:

* `https://sec-api.io/docs` (API docs) ([sec-api.io][12])

---

## 6. SEC / 13F Layer – Option B: Financial Modeling Prep

If you prefer **FMP** for 13F and related data, here are the concrete endpoints you can hit directly. ([Financial Modeling Prep][13])

**Base host**

* `https://financialmodelingprep.com`

### 6.1 13F Holdings – Form Thirteen

Tool: `fmp_13f_aum_tool`

* **Endpoint example:**
  `GET https://financialmodelingprep.com/api/v3/form-thirteen/{CIK}?date={YYYY-MM-DD}&apikey={API_KEY}` ([Financial Modeling Prep][14])
* Returns full 13F holdings and portfolio value; you can derive **equity AUM**.

### 6.2 13F Asset Allocation

Tool: `fmp_13f_asset_allocation_tool` (optional)

* **Endpoint:**
  `GET https://financialmodelingprep.com/api/v4/13f-asset-allocation?date={YYYY-MM-DD}&apikey={API_KEY}` ([Financial Modeling Prep][15])

### 6.3 Filings Extract – ownership by holder (advanced)

Tool: `fmp_filings_extract_tool` (optional)

* **Endpoint example:**
  `GET https://financialmodelingprep.com/stable/institutional-ownership/extract?cik={CIK}&year={YYYY}&quarter={Q}&apikey={API_KEY}` ([Financial Modeling Prep][16])

---

## 7. FMP – Public Company Profiles & Executives (Optional but Useful)

These are handy for **listed companies** in the same framework.

**Base host**

* `https://financialmodelingprep.com`

### 7.1 Company Profile (by symbol)

Tool: `fmp_company_profile_tool`

* **Endpoint:**
  `GET https://financialmodelingprep.com/api/v3/profile/{symbol}?apikey={API_KEY}` ([Financial Modeling Prep][17])

### 7.2 Company Profile (by CIK)

Tool: `fmp_company_profile_by_cik_tool`

* **Endpoint:**
  `GET https://financialmodelingprep.com/stable/profile-cik?cik={CIK}&apikey={API_KEY}` ([Financial Modeling Prep][18])

### 7.3 Key Executives

Tool: `fmp_key_executives_tool`

* **Endpoint:**
  `GET https://financialmodelingprep.com/api/v3/key-executives/{symbol}?apikey={API_KEY}` ([Financial Modeling Prep][19])

These give you:

* CEO & key execs
* High-level company description
* HQ, sector/industry, headcount, etc. ([Financial Modeling Prep][17])

---

[1]: https://bullhorn.github.io/rest-api-docs/?utm_source=chatgpt.com "API Reference - Bullhorn Open Source"
[2]: https://with-api-readme.readme.io/docs/funds "Funds"
[3]: https://with-api-readme.readme.io/docs/aums-1 "AUMs"
[4]: https://with-api-readme.readme.io/docs/managers-1 "Managers"
[5]: https://with-api-readme.readme.io/docs/firms-1 "Firms"
[6]: https://with-api-readme.readme.io/docs/persons-1 "Persons"
[11]: https://docs.tavily.com/documentation/api-reference/endpoint/search "Tavily Search - Tavily Docs"
[12]: https://sec-api.io/docs?utm_source=chatgpt.com "API Documentation"
[13]: https://site.financialmodelingprep.com/developer/docs/form-13f-api?utm_source=chatgpt.com "Form 13F API - Legacy"
[14]: https://site.financialmodelingprep.com/developer/docs/form-13f-api "Form 13F API - Legacy | Financial Modeling Prep"
[15]: https://site.financialmodelingprep.com/developer/docs/form-13-f-asset-allocation-diversification-api "13F Asset Allocation API - Legacy | Financial Modeling Prep"
[16]: https://site.financialmodelingprep.com/developer/docs/stable/filings-extract "Filings Extract API  | Financial Modeling Prep"
[17]: https://site.financialmodelingprep.com/developer/docs/companies-key-stats-free-api?utm_source=chatgpt.com "Company Profile API - Legacy"
[18]: https://site.financialmodelingprep.com/developer/docs?utm_source=chatgpt.com "Free Stock Market API and Financial Statements API... | FMP"
[19]: https://site.financialmodelingprep.com/developer/docs/key-executives-api?utm_source=chatgpt.com "Executives API - Legacy"

