package integration_test

import (
	"encoding/json"
	"notification-service/src/internal/domain"
	"notification-service/src/internal/service"
	"notification-service/src/pkg"
	"testing"
	"time"

	"github.com/streadway/amqp"
	"github.com/stretchr/testify/assert"
)

func TestDeliveryFailIntegration(t *testing.T) {
	conn, _ := amqp.Dial("amqp://guest:guest@rabbitmq:5672/")
	defer conn.Close()
	ch, _ := conn.Channel()
	defer ch.Close()

	q, _ := ch.QueueDeclare("delivery_fail_queue", true, false, false, false, nil)

	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliveryFailService{Emailer: mockEmailer}

	msgBody, _ := json.Marshal(domain.DeliveryFail{
		RefundAmount:  100.0,
		ReceiverEmail: "john@example.com",
		ReceiverName:  "John",
		OrderID:       "order-123",
		ProductName:   "Laptop Bag",
	})
	err := ch.Publish("", q.Name, false, false, amqp.Publishing{
			ContentType: "application/json",
			Body:        msgBody,
		},
	)
	if err != nil {
	t.Fatalf("failed to publish message: %v", err)
	}

	svc.SendDeliveryFailNotification(msgBody)
	time.Sleep(1 * time.Second)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendDeliveryFailNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}
