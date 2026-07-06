from job_radar.pipeline import company_from_url, parse_urls


def test_company_name_from_ats_and_domain_urls():
    assert company_from_url("https://boards.greenhouse.io/gitlab") == "Gitlab"
    assert company_from_url("https://jobs.lever.co/acme-co") == "Acme Co"
    assert company_from_url("https://www.stripe.com/jobs") == "Stripe"


def test_parse_urls_splits_on_whitespace_commas_newlines():
    text = "https://a.com/careers, https://b.com/jobs\nhttps://c.com"
    assert parse_urls(text) == ["https://a.com/careers", "https://b.com/jobs", "https://c.com"]
    assert parse_urls("  https://only.com  ") == ["https://only.com"]
    assert parse_urls("") == []
