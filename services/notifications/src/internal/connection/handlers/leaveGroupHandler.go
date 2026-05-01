package handlers

import (
	"context"
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/service"

	"github.com/streadway/amqp"
)

type LeaveGroupHandler struct {
	LeaveGroupService service.LeaveGroupService
}

func (h *LeaveGroupHandler) DeclareQueue(ch *amqp.Channel, queueName string) (amqp.Queue, error) {
	return ch.QueueDeclare(queueName, true, false, false, false, nil)
}

func (h *LeaveGroupHandler) SetupConsumer(ch *amqp.Channel, queueName string) (<-chan amqp.Delivery, error) {
	return ch.Consume(queueName, "", true, false, false, false, nil)
}

func (h *LeaveGroupHandler) SetupLeaveGroupChannel(ctx context.Context, ch *amqp.Channel, cfg config.AppConfig) {
	defer ch.Close()

	q, err := h.DeclareQueue(ch, cfg.LeaveGroupQueueName)
	if err != nil {
		log.Panicf("leave group queue declare failed: %v", err)
	}

	msgs, err := h.SetupConsumer(ch, q.Name)
	if err != nil {
		log.Panicf("leave group consumer setup failed: %v", err)
	}

	go func() {
		for {
			select {
			case msg, ok := <-msgs:
				if !ok {
					return
				}
				h.LeaveGroupService.SendLeaveGroupNotification(msg.Body)
			case <-ctx.Done():
				log.Println("Stopping Leave Group handler due to context cancellation.")
				return
			}
		}
	}()

	log.Println("Waiting for Leave Group messages...")
	<-ctx.Done()
}
