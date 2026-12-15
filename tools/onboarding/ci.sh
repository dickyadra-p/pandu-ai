#!/bin/sh
set -eu

case "$1" in
  check)
    git diff --check HEAD^ HEAD
    test -z "$(gofmt -l main.go main_test.go)"
    go vet ./...
    go test -race -count=1 -json ./...
    ;;
  build)
    test "$(git rev-parse HEAD)" = "$FIXTURE_COMMIT"
    test -z "$(git status --porcelain --untracked-files=no)"
    mode=$(cat release-mode.txt)
    mkdir -p out
    go build -trimpath -ldflags "-X main.releaseMode=$mode -X main.sourceCommit=$FIXTURE_COMMIT" -o out/search .
    ;;
  *)
    exit 2
    ;;
esac
