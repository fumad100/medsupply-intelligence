.PHONY: install demo dashboard test run clean

install:
	python3 -m pip install -r requirements.txt

demo:
	PYTHONPATH=src python3 scripts/build_demo.py

dashboard:
	PYTHONPATH=src python3 scripts/build_static_dashboard.py

test:
	PYTHONPATH=src pytest -q

run:
	PYTHONPATH=src streamlit run app.py

clean:
	rm -f data/processed/*.csv data/processed/*.json artifacts/*.joblib docs/index.html

