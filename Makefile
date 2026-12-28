all:
	./build-linux.sh

fetch:
	git fetch --all --prune

source:
	{ for f in src/*.asm src/*.inc src/*.cfg src/dat/*.inc src/bins.xml Makefile; do \
	    echo "================================================================"; \
	    echo "### FICHIER : $$f"; \
	    echo "================================================================"; \
	    cat "$$f"; \
	    echo; \
	done; } > tmp.txt

gitpush:
	echo "commit: $(m)"
	git pull
	git add .
	git commit -m "$(m)" || echo "Nothing to commit"
	git push

