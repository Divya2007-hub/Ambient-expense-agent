install:
	pip install -r requirements.txt

run:
	uvicorn app.fast_api_app:app --reload

start:
	python app/fast_api_app.py

test:
	pytest

clean:
	find . -type d -name "__pycache__" -exec rm -r {} +