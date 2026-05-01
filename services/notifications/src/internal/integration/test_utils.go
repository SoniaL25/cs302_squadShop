package integration

import (
	"os"
)

// GetRabbitMQURL returns the broker URL depending on environment
func GetRabbitMQURL() string {
	// If DOCKER_ENV is set, assume we are inside docker-compose network
	if os.Getenv("DOCKER_ENV") == "true" {
		return "amqp://guest:guest@rabbitmq:5672/"
	}
	// Default: local dev (RabbitMQ exposed on localhost:5672)
	return "amqp://guest:guest@localhost:5672/"
}
