package handlers

import (
	"context"
	"log"
	"notification-service/src/configs"
	"notification-service/src/internal/service"

	"github.com/streadway/amqp"
)

type DeliverySuccessHandler struct {
	DeliverySuccessService service.DeliverySuccessService
}

func (h *DeliverySuccessHandler) DeclareQueue(ch *amqp.Channel, queueName string) (amqp.Queue, error) {
	return ch.QueueDeclare(queueName, true, false, false, false, nil)
}

func (h *DeliverySuccessHandler) SetupConsumer(ch *amqp.Channel, queueName string) (<-chan amqp.Delivery, error) {
	return ch.Consume(queueName, "", true, false, false, false, nil)
}

func (h *DeliverySuccessHandler) SetupDeliverySuccessChannel(
	ctx context.Context, 
	ch *amqp.Channel, 
	cfg config.AppConfig,
) {
	defer ch.Close()

	q, err := h.DeclareQueue(ch, cfg.DeliverySuccessQueueName)
	if err != nil {
		log.Panicf("delivery success queue declare failed: %v", err)
	}

	msgs, err := h.SetupConsumer(ch, q.Name)
	if err != nil {
		log.Panicf("delivery success consumer setup failed: %v", err)
	}

	go func() {
		for {
			select {
			case msg, ok := <-msgs:
				if !ok {
					return
				}
				h.DeliverySuccessService.SendDeliverySuccessNotification(msg.Body)
			case <-ctx.Done():
				log.Println("Stopping Delivery Success handler due to context cancellation.")
				return
			}
		}
	}()

	log.Println("Waiting for Delivery Success messages...")
	<-ctx.Done()
}
