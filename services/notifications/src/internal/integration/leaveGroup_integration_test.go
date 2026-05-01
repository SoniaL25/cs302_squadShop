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

func TestLeaveGroupIntegration(t *testing.T) {
	conn, _ := amqp.Dial("amqp://guest:guest@rabbitmq:5672/")
	defer conn.Close()
	ch, _ := conn.Channel()
	defer ch.Close()

	q, _ := ch.QueueDeclare("leave_group_queue", true, false, false, false, nil)

	mockEmailer := &pkg.MockEmailer{}
	svc := service.LeaveGroupService{Emailer: mockEmailer}

	msgBody, _ := json.Marshal(domain.LeaveGroup{
		RefundAmount:  50.0,
		ReceiverEmail: "alice@example.com",
		ReceiverName:  "Alice",
		ProductName:   "Shoes",
	})
	err := ch.Publish("", q.Name, false, false, amqp.Publishing{
		ContentType: "application/json",
		Body:        msgBody,
	})
	if err != nil {
		t.Fatalf("failed to publish message: %v", err)
	}

	svc.SendLeaveGroupNotification(msgBody)
	time.Sleep(1 * time.Second)

	assert.Equal(t, 1, len(mockEmailer.FunctionsCalled))
	assert.Equal(t, "SendLeaveGroupNotification", mockEmailer.FunctionsCalled[0].FunctionName)
}
