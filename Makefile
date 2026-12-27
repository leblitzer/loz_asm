all:
	./build-linux.sh

gitpush:
	echo "commit: $(m)"
	git pull
	git add .
	git commit -m "$(m)" || echo "Nothing to commit"
	git push

