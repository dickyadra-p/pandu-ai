package main

import "testing"

func TestSearch(t *testing.T) {
	guides := []guide{
		{Queries: []string{"setup go"}, Title: "Setup", Source: "fixture://setup", Allowed: true},
		{Queries: []string{"private"}, Title: "Private", Source: "fixture://private"},
	}
	cases := []struct {
		name  string
		query string
		want  result
	}{
		{"authorized", "setup go", result{Title: "Setup", Source: "fixture://setup"}},
		{"normalized", " SETUP   GO ", result{Title: "Setup", Source: "fixture://setup"}},
		{"unsupported", "missing guide", result{Fallback: "fixture://onboarding/index"}},
		{"outside allowlist", "private", result{Fallback: "fixture://onboarding/index"}},
	}
	for _, tc := range cases {
		t.Run(tc.name, func(t *testing.T) {
			if got := search(guides, tc.query); got != tc.want {
				t.Fatalf("got %+v, want %+v", got, tc.want)
			}
		})
	}
}
