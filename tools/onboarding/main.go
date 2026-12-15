package main

import (
	"encoding/json"
	"errors"
	"flag"
	"fmt"
	"os"
	"strings"
)

var releaseMode = "normal"
var sourceCommit = "test"

type guide struct {
	Queries []string `json:"queries"`
	Title   string   `json:"title"`
	Source  string   `json:"source"`
	Allowed bool     `json:"allowed"`
}

type result struct {
	Title    string `json:"title,omitempty"`
	Source   string `json:"source,omitempty"`
	Fallback string `json:"fallback,omitempty"`
}

func normalize(query string) string {
	return strings.ToLower(strings.Join(strings.Fields(query), " "))
}

func search(guides []guide, query string) result {
	query = normalize(query)
	for _, entry := range guides {
		if !entry.Allowed {
			continue
		}
		for _, alias := range entry.Queries {
			if query == normalize(alias) {
				return result{Title: entry.Title, Source: entry.Source}
			}
		}
	}
	return result{Fallback: "fixture://onboarding/index"}
}

func loadGuides(path string) ([]guide, error) {
	content, err := os.ReadFile(path)
	if err != nil {
		return nil, err
	}
	var guides []guide
	if err := json.Unmarshal(content, &guides); err != nil {
		return nil, err
	}
	if len(guides) == 0 {
		return nil, errors.New("empty corpus")
	}
	return guides, nil
}

func run() error {
	corpus := flag.String("corpus", "", "synthetic corpus path")
	query := flag.String("query", "", "fixture query")
	ready := flag.Bool("ready", false, "check the local corpus can be loaded")
	flag.Parse()
	guides, err := loadGuides(*corpus)
	if err != nil {
		return err
	}
	output := json.NewEncoder(os.Stdout)
	if *ready {
		return output.Encode(map[string]string{"status": "ready", "commit": sourceCommit})
	}
	answer := search(guides, *query)
	if releaseMode == "drop-smoke-source" && normalize(*query) == "akses repo" {
		answer.Source = ""
	}
	return output.Encode(answer)
}

func main() {
	if err := run(); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
