from conftest import SAMPLE

from job_radar.extract import extract_roles


def _roles():
    return extract_roles(SAMPLE.read_text(encoding="utf-8"), base_url="https://acme.com/careers")


def test_extracts_the_six_real_roles_and_no_nav():
    roles = _roles()
    titles = {r.title for r in roles}
    assert titles == {
        "Senior Data Engineer",
        "Machine Learning Engineer",
        "Automation Specialist",
        "Product Manager",
        "Marketing Intern",
        "Software Engineer, Backend",
    }


def test_drops_navigation_and_boilerplate():
    titles = {r.title for r in _roles()}
    for junk in {
        "Home",
        "About Us",
        "Careers",
        "Engineering Blog",
        "View all jobs",
        "Benefits",
        "Life at Acme",
    }:
        assert junk not in titles


def test_resolves_relative_urls_and_reads_location():
    roles = {r.title: r for r in _roles()}
    assert roles["Senior Data Engineer"].url == "https://acme.com/jobs/senior-data-engineer"
    assert roles["Senior Data Engineer"].location == "Remote"
    # Absolute ATS URLs are kept as-is.
    assert roles["Machine Learning Engineer"].url.startswith("https://boards.greenhouse.io")
