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

func TestDeliverySuccessIntegration(t *testing.T) {
	conn, _ := amqp.Dial("amqp://guest:guest@rabbitmq:5672/")
	defer conn.Close()
	ch, _ := conn.Channel()
	defer ch.Close()

	q, _ := ch.QueueDeclare("delivery_success_queue", true, false, false, false, nil)

	mockEmailer := &pkg.MockEmailer{}
	svc := service.DeliverySuccessService{Emailer: mockEmailer}

	msgBody, _ := json.Marshal(domain.DeliverySuccess{
		Amount:        75.0,
		ReceiverEmail: "mary@example.com",
		ReceiverName:  "Mary",
		OrderID:       "order-456",
		ProductName:   "Smartwatch",
	})
	err := ch.Publish(
		"", 
		q.Name, 
		false, 
		false, 
		amqp.Publishing{
			ContentType: "application/json",
			Body:        msgBody,
		},
	)
	if err != nil {
		t.Fatalf("failed to publish message: %v", err)
	}

	svc.SendDeliverySuccessNotification(msgBody)
	time.Sleep(1 * time.Second)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendDeliverySuccessNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}
