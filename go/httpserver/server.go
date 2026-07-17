package main

import (
	"encoding/json"
	"errors"
	"log"
	"net/http"
)

// Request is the JSON body accepted by POST /compute.
type Request struct {
	Numbers []int `json:"numbers"`
}

// Response is the JSON body returned by POST /compute.
type Response struct {
	Count int     `json:"count"`
	Sum   int     `json:"sum"`
	Min   int     `json:"min"`
	Max   int     `json:"max"`
	Mean  float64 `json:"mean"`
}

// ErrEmpty is returned when the request carries no numbers.
var ErrEmpty = errors.New("numbers is empty")

// computeStats is the pure business logic behind the endpoint, kept separate
// from HTTP plumbing so it can be unit-tested on its own.
func computeStats(nums []int) (Response, error) {
	if len(nums) == 0 {
		return Response{}, ErrEmpty
	}
	r := Response{Count: len(nums), Min: nums[0], Max: nums[0]}
	for _, v := range nums {
		r.Sum += v
		if v < r.Min {
			r.Min = v
		}
		if v > r.Max {
			r.Max = v
		}
	}
	r.Mean = float64(r.Sum) / float64(len(nums))
	return r, nil
}

// computeHandler serves the single /compute endpoint.
func computeHandler(w http.ResponseWriter, req *http.Request) {
	if req.Method != http.MethodPost {
		http.Error(w, "method not allowed", http.StatusMethodNotAllowed)
		return
	}
	var in Request
	if err := json.NewDecoder(req.Body).Decode(&in); err != nil {
		http.Error(w, "invalid json: "+err.Error(), http.StatusBadRequest)
		return
	}
	resp, err := computeStats(in.Numbers)
	if err != nil {
		http.Error(w, err.Error(), http.StatusBadRequest)
		return
	}
	w.Header().Set("Content-Type", "application/json")
	if err := json.NewEncoder(w).Encode(resp); err != nil {
		// Status line is already committed; nothing left but to log it.
		log.Printf("encode response: %v", err)
	}
}

// newMux wires the single endpoint and returns the router.
func newMux() *http.ServeMux {
	mux := http.NewServeMux()
	mux.HandleFunc("/compute", computeHandler)
	return mux
}
