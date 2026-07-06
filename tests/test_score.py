from conftest import SAMPLE

from job_radar.models import Profile, Role
from job_radar.pipeline import scan_html
from job_radar.score import score_role

DATA_PROFILE = Profile(
    target_roles=["data engineer", "machine learning engineer", "automation"],
    skills=["python", "sql", "docker", "airflow"],
    seniority_years=3,
)


def test_target_role_scores_higher_than_unrelated():
    de = score_role(Role(title="Data Engineer"), DATA_PROFILE)
    mkt = score_role(Role(title="Marketing Intern"), DATA_PROFILE)
    assert de.fit_score > mkt.fit_score
    assert "target role" in de.fit_why.lower()


def test_senior_is_downweighted_for_junior_profile():
    junior = Profile(target_roles=["data engineer"], skills=[], seniority_years=2)
    senior = score_role(Role(title="Senior Data Engineer"), junior)
    mid = score_role(Role(title="Data Engineer"), junior)
    assert senior.fit_score < mid.fit_score


def test_pipeline_sorts_by_fit_and_scores_every_role():
    result = scan_html(SAMPLE.read_text(encoding="utf-8"), "https://acme.com/careers", DATA_PROFILE)
    assert result.count == 6
    scores = [r.fit_score for r in result.roles]
    assert scores == sorted(scores, reverse=True)  # best fit first
    # A data/automation role should top a data-focused profile.
    assert result.roles[0].title in {
        "Machine Learning Engineer",
        "Senior Data Engineer",
        "Automation Specialist",
    }
