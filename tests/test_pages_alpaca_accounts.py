from __future__ import annotations

from ihm.pages import alpaca_accounts


def test_pages_alpaca_accounts_importable() -> None:
    assert hasattr(alpaca_accounts, "__doc__")


def test_format_currency_handles_invalid_values() -> None:
    assert alpaca_accounts._format_currency("1234.5") == "$1,234.50"
    assert alpaca_accounts._format_currency(None) == "—"


def test_positions_display_converts_broker_ratios_without_changing_raw_values():
    import pandas as pd
    source=pd.DataFrame(dict(symbol=['FLEX'],side=['long'],qty=['13'],avg_entry_price=['72.329231'],
        current_price=['66.67'],market_value=['866.71'],unrealized_pl=['-73.57'],unrealized_plpc=['-0.07824'],
        asset_marginable=[True],asset_shortable=[False]))
    display=alpaca_accounts._positions_display_frame(source)
    assert round(display.iloc[0].unrealized_plpc,3)==-7.824
    assert display.iloc[0].qty==13 and display.iloc[0].asset_marginable=='Oui'
    assert display.iloc[0].asset_shortable=='Non' and display.iloc[0].side=='LONG — achat'
    assert source.iloc[0].unrealized_plpc=='-0.07824' and source.iloc[0].qty=='13'


def test_positions_columns_use_winner_sessions_and_explicit_new_york_exit():
    columns=alpaca_accounts._positions_column_config()
    assert columns['holding_sessions']['label']=='Séances détenues'
    assert 'entrée incluse' in columns['holding_sessions']['help']
    assert columns['exit_due_at']['label']=='Sortie prévue (New York)'
    assert columns['exit_due_at']['type_config']['timezone']=='America/New_York'


def test_ihm_brokers_page_failover_doctrine() -> None:
    summary = {
        "primary_broker": "alpaca",
        "secondary_broker": "ibkr",
        "circuit_breaker_threshold": 3,
        "mode_when_tripped": "secondary_read_only",
        "writes_suspended": True,
        "resume_flag_path": "F:/projets/artifacts/failover/RESUME",
        "resume_flag_present": False,
    }

    frame = alpaca_accounts._build_failover_doctrine_dataframe(summary)

    assert not frame.empty
    values = frame.set_index("Champ")["Valeur"].to_dict()
    assert values["Broker primaire"] == "alpaca"
    assert values["Broker secondaire"] == "ibkr"
    assert values["Écritures suspendues"] == "Oui"


