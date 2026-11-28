# WardLume

A health-system capacity, recovery, and resource-efficiency analytics project.

```sh
python -m pip install -r requirements.txt
WARDLUME_MOCK=1 python -m streamlit run app/Home.py
```

The mock app uses synthetic examples. See [SCHEMA.md](SCHEMA.md) for the shared contract and [method notes](docs/method_notes.md) for open modelling decisions.

Use one role branch per person (`data/…`, `model/…`, `app/…`), open small pull requests, and integrate into main at least every six hours. Tell the folder owner before editing their files. Keep source CSVs local pending a licence and hackathon rules check.
