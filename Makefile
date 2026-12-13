PY ?= python3

.PHONY: dev icons iso iso-docker check clean

dev:            ## windowed shell (430x932)
	./scripts/dev-run.sh

icons:          ## export assets/icons/*.svg from the vector glyphs
	$(PY) scripts/gen-icons.py

iso:            ## build dist/iosp-amd64-<date>.iso (root, Debian host)
	sudo ./scripts/build-iso.sh amd64

iso-docker:     ## same, but inside Debian 12 Docker (no Debian host needed)
	./scripts/build-iso-docker.sh amd64

check:          ## byte-compile every module
	$(PY) -m compileall -q src/springboard && echo OK

clean:
	rm -rf build dist .venv
	find src scripts -name '__pycache__' -prune -exec rm -rf {} +
