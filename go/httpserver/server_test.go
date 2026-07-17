package main

import (
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func TestComputeStats(t *testing.T) {
	tests := []struct {
		name    string
		nums    []int
		want    Response
		wantErr error
	}{
		{"basic", []int{1, 2, 3, 4}, Response{Count: 4, Sum: 10, Min: 1, Max: 4, Mean: 2.5}, nil},
		{"single", []int{9}, Response{Count: 1, Sum: 9, Min: 9, Max: 9, Mean: 9}, nil},
		{"negatives", []int{-5, 5}, Response{Count: 2, Sum: 0, Min: -5, Max: 5, Mean: 0}, nil},
		{"empty", nil, Response{}, ErrEmpty},
	}
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			got, err := computeStats(tt.nums)
			if tt.wantErr != nil {
				if !errors.Is(err, tt.wantErr) {
					t.Fatalf("err = %v, want %v", err, tt.wantErr)
				}
				return
			}
			if err != nil {
				t.Fatalf("unexpected err = %v", err)
			}
			if got != tt.want {
				t.Errorf("got %+v, want %+v", got, tt.want)
			}
		})
	}
}

func TestComputeHandler(t *testing.T) {
	tests := []struct {
		name       string
		method     string
		body       string
		wantStatus int
		wantResp   *Response
	}{
		{"ok", http.MethodPost, `{"numbers":[1,2,3,4]}`, http.StatusOK, &Response{Count: 4, Sum: 10, Min: 1, Max: 4, Mean: 2.5}},
		{"single", http.MethodPost, `{"numbers":[9]}`, http.StatusOK, &Response{Count: 1, Sum: 9, Min: 9, Max: 9, Mean: 9}},
		{"empty_numbers", http.MethodPost, `{"numbers":[]}`, http.StatusBadRequest, nil},
		{"bad_json", http.MethodPost, `{oops}`, http.StatusBadRequest, nil},
		{"wrong_type", http.MethodPost, `{"numbers":"x"}`, http.StatusBadRequest, nil},
		{"wrong_method", http.MethodGet, ``, http.StatusMethodNotAllowed, nil},
	}
	mux := newMux()
	for _, tt := range tests {
		t.Run(tt.name, func(t *testing.T) {
			req := httptest.NewRequest(tt.method, "/compute", strings.NewReader(tt.body))
			rec := httptest.NewRecorder()
			mux.ServeHTTP(rec, req)

			if rec.Code != tt.wantStatus {
				t.Fatalf("status = %d, want %d (body=%q)", rec.Code, tt.wantStatus, rec.Body.String())
			}
			if tt.wantResp == nil {
				return
			}
			if ct := rec.Header().Get("Content-Type"); ct != "application/json" {
				t.Errorf("Content-Type = %q, want application/json", ct)
			}
			var got Response
			if err := json.NewDecoder(rec.Body).Decode(&got); err != nil {
				t.Fatalf("decode response: %v", err)
			}
			if got != *tt.wantResp {
				t.Errorf("resp = %+v, want %+v", got, *tt.wantResp)
			}
		})
	}
}
