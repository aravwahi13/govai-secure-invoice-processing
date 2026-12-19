setup:
	python -m pip install -r requirements-dev.txt
run-api:
	uvicorn app.api.main:app --reload
run-ui:
	streamlit run app/ui/Home.py
test:
	pytest
lint:
	ruff check .
typecheck:
	mypy shared governance agents app
security:
	bandit -q -r shared governance agents app && pip-audit -r requirements.txt
eval:
	python eval/run_eval.py
docker-up:
	docker compose up --build
