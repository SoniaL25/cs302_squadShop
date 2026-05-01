package integration_test

import (
	"encoding/json"
	"testing"
	"time"

	"github.com/streadway/amqp"
	"github.com/stretchr/testify/assert"

	"notification-service/src/internal/domain"
	"notification-service/src/internal/integration"
)

func TestDepositIntegration(t *testing.T) {
	url := integration.GetRabbitMQURL()

	// Connect to RabbitMQ
	conn, err := amqp.Dial(url)
	assert.NoError(t, err)
	defer conn.Close()

	ch, err := conn.Channel()
	assert.NoError(t, err)
	defer ch.Close()

	// Declare a test queue
	q, err := ch.QueueDeclare(
		"test_deposit_queue",
		false,
		true,
		false,
		false,
		nil,
	)
	assert.NoError(t, err)

	// Publish message
	deposit := domain.Deposit{
		Amount:        100.0,
		ReceiverEmail: "bob@example.com",
		ReceiverName:  "Bob",
		ProductName:   "Gaming Mouse",
	}
	body, _ := json.Marshal(deposit)

	err = ch.Publish(
		"",     // default exchange
		q.Name, // routing key
		false,
		false,
		amqp.Publishing{
			ContentType: "application/json",
			Body:        body,
		},
	)
	assert.NoError(t, err)

	// Consume
	msgs, err := ch.Consume(q.Name, "", true, false, false, false, nil)
	assert.NoError(t, err)

	select {
	case msg := <-msgs:
		assert.Contains(t, string(msg.Body), "Gaming Mouse")
	case <-time.After(5 * time.Second):
		t.Fatal("Did not receive message in time")
	}
}
