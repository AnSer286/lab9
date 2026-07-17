package main

import (
	"bytes"
	"errors"
	"strings"
	"testing"
)

func TestCompute(t *testing.T) {
	tests := []struct {
		name    string
		in      Input
		want    Output
		wantErr error
	}{
		{
			name: "basic",
			in:   Input{Numbers: []int{1, 2, 3, 4, 5}},
			want: Output{Count: 5, Sum: 15, SumSquares: 55, Min: 1, Max: 5, Mean: 3.0},
		},
		{
			name: "single",
			in:   Input{Numbers: []int{7}},
			want: Output{Count: 1, Sum: 7, SumSquares: 49, Min: 7, Max: 7, Mean: 7.0},
		},
		{
			name: "negatives",
			in:   Input{Numbers: []int{-2, -1, 0, 3}},
			want: Output{Count: 4, Sum: 0, SumSquares: 14, Min: -2, Max: 3, Mean: 0.0},
		},
		{
			name: "all_same",
			in:   Input{Numbers: []int{4, 4, 4}},
			want: Output{Count: 3, Sum: 12, SumSquares: 48, Min: 4, Max: 4, Mean: 4.0},
		},
		{
			name:    "empty",
			in:      Input{Numbers: []int{}},
			wantErr: ErrEmpty,
		},
		{
			name:    "nil",
			in:      Input{Numbers: nil},
			wantErr: ErrEmpty,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := Compute(tt.in)
			if tt.wantErr != nil {
				if !errors.Is(err, tt.wantErr) {
					t.Fatalf("Compute() err = %v, want %v", err, tt.wantErr)
				}
				return
			}
			if err != nil {
				t.Fatalf("Compute() unexpected err = %v", err)
			}
			if got != tt.want {
				t.Errorf("Compute() = %+v, want %+v", got, tt.want)
			}
		})
	}
}

func TestRun(t *testing.T) {
	tests := []struct {
		name    string
		input   string
		want    string
		wantErr bool
	}{
		{
			name:  "valid",
			input: `{"numbers":[1,2,3]}`,
			want:  `{"count":3,"sum":6,"sum_squares":14,"min":1,"max":3,"mean":2}`,
		},
		{
			name:    "malformed_json",
			input:   `{"numbers":[1,2,`,
			wantErr: true,
		},
		{
			name:    "empty_numbers",
			input:   `{"numbers":[]}`,
			wantErr: true,
		},
		{
			name:    "wrong_type",
			input:   `{"numbers":"oops"}`,
			wantErr: true,
		},
	}

	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			var out bytes.Buffer
			err := run(strings.NewReader(tt.input), &out)
			if tt.wantErr {
				if err == nil {
					t.Fatalf("run() expected error, got nil (out=%q)", out.String())
				}
				return
			}
			if err != nil {
				t.Fatalf("run() unexpected err = %v", err)
			}
			got := strings.TrimSpace(out.String())
			if got != tt.want {
				t.Errorf("run() = %s, want %s", got, tt.want)
			}
		})
	}
}
