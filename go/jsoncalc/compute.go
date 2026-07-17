package main

import "errors"

// Input is the JSON payload read from stdin.
type Input struct {
	Numbers []int `json:"numbers"`
}

// Output is the JSON result written to stdout.
type Output struct {
	Count      int     `json:"count"`
	Sum        int     `json:"sum"`
	SumSquares int     `json:"sum_squares"`
	Min        int     `json:"min"`
	Max        int     `json:"max"`
	Mean       float64 `json:"mean"`
}

// ErrEmpty is returned when the input contains no numbers.
var ErrEmpty = errors.New("numbers is empty")

// Compute derives basic statistics from the input slice.
// It is a pure function so it can be unit-tested without any I/O.
func Compute(in Input) (Output, error) {
	n := len(in.Numbers)
	if n == 0 {
		return Output{}, ErrEmpty
	}

	out := Output{
		Count: n,
		Min:   in.Numbers[0],
		Max:   in.Numbers[0],
	}
	for _, v := range in.Numbers {
		out.Sum += v
		out.SumSquares += v * v
		if v < out.Min {
			out.Min = v
		}
		if v > out.Max {
			out.Max = v
		}
	}
	out.Mean = float64(out.Sum) / float64(n)
	return out, nil
}
