import sys

from app.scrapers import registry


def test_analyze_source():
    urls, human = registry.analyze_source('URL = "https://a.example/x"\nOTHER = "nope"\ndef f():\n    input()\n')
    assert urls == ("https://a.example/x",) and human


def test_analyze_no_input():
    assert registry.analyze_source("X = 1\n") == ((), False)


def test_readme_sections():
    text = (
        "## Sites to retry later\n- [ ] foo-bar.com\n## Automated sites\n- [x] 33across.com\n# Other\n- [x] zzz.com\n"
    )
    statuses = registry.parse_readme_statuses(text)
    assert statuses["foobar"][0] == "retry_later" and statuses["33across"][0] == "automated" and "zzz" not in statuses


def test_real_repo_scan_does_not_import():
    before = {module_name for module_name in sys.modules if "broker_sites" in module_name}
    infos = registry.all_scrapers()
    assert len(infos) > 200
    assert {module_name for module_name in sys.modules if "broker_sites" in module_name} == before
    assert any(info.needs_human for info in infos) and any(info.runnable for info in infos)
    assert any(not info.runnable for info in infos)
