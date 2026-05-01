package main

import (
	"context"
	config "notification-service/src/configs"
	"notification-service/src/internal/connection"
	"notification-service/src/pkg"
	"log"
	"os"
	"os/signal"
	"syscall"

	"github.com/joho/godotenv"
)

func main() {
	// Load .env file before accessing variables
	if err := godotenv.Load(); err != nil {
		log.Println("No .env file found, relying on system environment")
	}

	cfg, err := config.SetupEnv()
	if err != nil {
		log.Fatalf("config file is not loaded properly %v\n", err)
	}

	ctx, cancel := context.WithCancel(context.Background())

	sigCh := make(chan os.Signal, 1)
	signal.Notify(sigCh, syscall.SIGINT, syscall.SIGTERM)

	go func() {
		<-sigCh
		log.Printf("Received interrupt signal, shutting down...")
		cancel()
	}()

	// Inject dependency for emailer
	emailer := &pkg.Emailer{}
	emailerInterface := emailer.SetupEmailer(cfg)

	// Start consumer server for all four queues
	connection.StartAMQPConsumerServer(ctx, cfg, emailerInterface)

	<-ctx.Done()
	log.Print("Application shutdown completed.")
}
