// Command httpserver is a minimal Go HTTP service exposing a single endpoint,
// POST /compute, which returns basic statistics for a list of numbers
// (variant 4, task 1 — simple Go HTTP server with one endpoint).
//
// The listen address defaults to :8080 and can be overridden with the ADDR
// environment variable (e.g. ADDR=127.0.0.1:0 to grab a random free port,
// which the integration tests rely on).
package main

import (
	"context"
	"errors"
	"log"
	"net"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"
)

func main() {
	addr := os.Getenv("ADDR")
	if addr == "" {
		addr = ":8080"
	}
	if err := serve(addr); err != nil {
		log.Fatalf("server: %v", err)
	}
}

// serve binds addr, runs the server and shuts it down gracefully on SIGINT or
// SIGTERM. It returns nil on a clean shutdown and the underlying error on
// failure so main can decide the exit code.
func serve(addr string) error {
	ln, err := net.Listen("tcp", addr)
	if err != nil {
		return err
	}
	log.Printf("listening on http://%s/compute", ln.Addr().String())

	srv := &http.Server{
		Handler:           newMux(),
		ReadHeaderTimeout: 5 * time.Second,
	}

	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	defer stop()

	errCh := make(chan error, 1)
	go func() {
		errCh <- srv.Serve(ln)
	}()

	select {
	case err := <-errCh:
		if errors.Is(err, http.ErrServerClosed) {
			return nil
		}
		return err
	case <-ctx.Done():
		shutdownCtx, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancel()
		return srv.Shutdown(shutdownCtx)
	}
}
