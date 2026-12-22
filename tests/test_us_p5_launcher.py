import pytest

from scripts.research import us_p5_forward, us_p5_launcher


@pytest.fixture
def switches(tmp_path, monkeypatch):
    settings = tmp_path / 'batch.yaml'
    monkeypatch.setenv('ALPHA_TRADE_BATCH_CONFIG_PATH', str(settings))
    monkeypatch.setattr(us_p5_launcher, 'LOG', tmp_path / 'launcher.log')
    launches = []
    monkeypatch.setattr(us_p5_forward, 'run', lambda check: launches.append(check))
    return settings, launches


def test_toggle_reloads_without_affecting_pipeline(switches):
    settings, launches = switches
    settings.write_text('us_pipeline:\n  enabled: true\n  p5_forward_enabled: false\n')
    us_p5_launcher.run()
    us_p5_launcher.run(check=True)
    assert launches == []
    assert 'DISABLED' in us_p5_launcher.LOG.read_text(encoding='utf-8')
    settings.write_text('us_pipeline:\n  enabled: false\n  p5_forward_enabled: true\n')
    us_p5_launcher.run()
    us_p5_launcher.run(check=True)
    assert launches == [False, True]


@pytest.mark.parametrize('cfg', ['{}', 'us_pipeline: {}', 'us_pipeline: {p5_forward_enabled: "false"}',
                                 'us_pipeline: {p5_forward_enabled: 1}'])
def test_invalid_or_absent_setting_stops_before_replay(switches, cfg):
    settings, launches = switches
    settings.write_text(cfg)
    with pytest.raises(ValueError, match='p5_forward_enabled'):
        us_p5_launcher.run()
    assert not launches
    assert 'CONFIG_ERROR' in us_p5_launcher.LOG.read_text(encoding='utf-8')


def test_v2_schedule_and_v1_control_are_separate(switches, monkeypatch):
    from scripts.research import us_p5_forward_v2
    settings, launches = switches
    monkeypatch.setattr(us_p5_forward_v2, 'run', lambda: launches.append('v2'))
    settings.write_text('us_pipeline:\n  p5_forward_enabled: true\n  p5_forward_version: 2\n')
    us_p5_launcher.run()
    us_p5_launcher.run(check=True)
    assert launches == ['v2', True]
