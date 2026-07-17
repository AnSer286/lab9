// Command jsoncalc reads a JSON object from stdin, computes basic statistics
// and writes the result as JSON to stdout. It is invoked from Python via
// subprocess (variant 4, task 4 — Python -> Go data exchange over JSON).
package main

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
)

func main() {
	if err := run(os.Stdin, os.Stdout); err != nil {
		fmt.Fprintf(os.Stderr, "jsoncalc: %v\n", err)
		os.Exit(1)
	}
}

// run wires stdin -> Compute -> stdout. Split out from main so the full
// pipeline can be exercised in tests with in-memory buffers.
func run(stdin io.Reader, stdout io.Writer) error {
	var in Input
	if err := json.NewDecoder(stdin).Decode(&in); err != nil {
		return fmt.Errorf("decode input: %w", err)
	}

	out, err := Compute(in)
	if err != nil {
		return fmt.Errorf("compute: %w", err)
	}

	if err := json.NewEncoder(stdout).Encode(out); err != nil {
		return fmt.Errorf("encode output: %w", err)
	}
	return nil
}
