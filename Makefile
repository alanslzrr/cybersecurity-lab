.PHONY: network linux database crypto suricata siem-data splunk elastic test diagrams workbook pdf clean

network:
	lab/scenarios/network.sh

linux:
	lab/scenarios/linux.sh

database:
	lab/scenarios/database.sh

crypto:
	docker compose build -q dns
	docker run --rm --network none -v "$(CURDIR)/lab/scenarios:/scenarios:ro" -v "$(CURDIR)/evidence:/evidence" \
	  security-lab/toolbox sh /scenarios/crypto.sh

suricata:
	lab/suricata/analyse.sh | diff lab/suricata/expected.txt -

siem-data:
	python3 lab/siem/generate_logs.py build/siem

splunk: siem-data
	SPLUNK_GENERAL_TERMS="$(SPLUNK_GENERAL_TERMS)" docker compose --profile splunk up -d --wait --wait-timeout 600 splunk
	python3 lab/siem/splunk.py --load

elastic: siem-data
	docker compose --profile elastic up -d --wait elasticsearch kibana
	python3 lab/siem/elastic.py --load

test:
	python3 -m pytest -q tests

diagrams:
	python3 tools/diagrams.py

workbook:
	python3 9-threat-analysis-and-risk/build_workbook.py

pdf: diagrams
	python3 tools/pdf/build.py

clean:
	docker compose --profile splunk --profile elastic down --volumes --remove-orphans
